/**
 * Hitchin Group checkers — a small API behind the domain and broadband widgets.
 *
 *   GET  /api/domain?q=acme            -> availability for acme.co.uk, acme.uk, acme.com ... (Porkbun)
 *   GET  /api/broadband/addresses?postcode=SG5 1JE   -> address list (ICUK)
 *   POST /api/broadband/availability {address}|{postcode} -> what the line can get (ICUK)
 *
 * Credentials never reach the browser. Set them as Worker secrets in the Cloudflare
 * dashboard (Workers & Pages > hitchin-checkers > Settings > Variables and Secrets):
 *   PORKBUN_API_KEY, PORKBUN_SECRET_KEY  (a Porkbun key with read permission only)
 *   ICUK_API_USER, ICUK_API_PASS         (an ICUK API user limited to broadband availability;
 *                                        ICUK must allow stat01's IP, 108.61.196.145/32)
 */

const ALLOWED_ORIGIN = /^https:\/\/(www\.)?(hitchin\.(online|domains|host|cloud|digital|it|group)|check\.hitchin\.digital|hitchin-checkers\.[a-z0-9-]+\.workers\.dev)$/;
// ICUK only accepts allow-listed IPs, so calls go via a pass-through relay on stat01 (fixed IP)
const ICUK_RELAY = 'https://icuk-relay.hitchin.digital/relay.php';
const PORKBUN_HOST = 'https://api.porkbun.com/api/json/v3';
const DOMAIN_CACHE_SECONDS = 600;     // 10 minutes
const PRICE_CACHE_SECONDS = 43200;    // 12 hours, for Porkbun's price list and the USD->GBP rate
const FX_URL = 'https://api.frankfurter.dev/v1/latest?base=USD&symbols=GBP';
const BROADBAND_CACHE_SECONDS = 3600; // 1 hour

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin') || '';
    const cors = corsHeaders(origin);

    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (origin && !ALLOWED_ORIGIN.test(origin)) return json({ error: 'forbidden' }, 403, cors);

    try {
      if (url.pathname === '/api/domain' && request.method === 'GET') {
        if (!(await allowed(env.DOMAIN_LIMIT, request))) return json({ error: 'busy' }, 429, cors);
        return json(await domainCheck(url.searchParams.get('q') || '', env, ctx), 200, cors);
      }
      if (url.pathname === '/api/broadband/addresses' && request.method === 'GET') {
        if (!(await allowed(env.BROADBAND_LIMIT, request))) return json({ error: 'busy' }, 429, cors);
        return json(await addresses(url.searchParams.get('postcode') || '', env, ctx), 200, cors);
      }
      if (url.pathname === '/api/broadband/availability' && request.method === 'POST') {
        if (!(await allowed(env.BROADBAND_LIMIT, request))) return json({ error: 'busy' }, 429, cors);
        const body = await request.json().catch(() => ({}));
        return json(await availability(body, env, ctx), 200, cors);
      }
      if (url.pathname === '/api/broadband/_fields' && request.method === 'GET') { // TEMPORARY: field survey, remove after
        const pc = normalisePostcode(url.searchParams.get('postcode') || '');
        const data = await icuk(env, 'p=availability&pc=' + encodeURIComponent(pc.replace(' ', '')));
        const keys = {}, money = {};
        const walk = (o, path) => { if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { const kp = path + '.' + (Array.isArray(o) ? '[]' : k); if (!Array.isArray(o)) keys[kp] = (keys[kp] || 0) + 1; if (/price|cost|charge|fee|rental|amount|tariff|monthly|install|connection|setup/i.test(k)) (money[kp] = money[kp] || new Set()).add(JSON.stringify(v).slice(0, 80)); walk(v, Array.isArray(o) ? path + '[]' : kp); } };
        walk(data, '');
        const sample = (data.products || []).slice(0, 2);
        return json({ keys, money: Object.fromEntries(Object.entries(money).map(([k, v]) => [k, [...v].slice(0, 8)])), sample }, 200, cors);
      }
      if (url.pathname.startsWith('/api/')) return json({ error: 'not found' }, 404, cors);
      return env.ASSETS.fetch(request);
    } catch (err) {
      const status = err.status || 502;
      if (err.debug) console.log('checker error:', err.debug); // visible in Workers logs only
      return json({ error: err.publicMessage || 'unavailable' }, status, cors);
    }
  }
};

/* ------------------------------------------------------------------ domains */

function cleanLabel(q) {
  q = String(q).trim().toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
  return q;
}

async function domainCheck(q, env, ctx) {
  if (!env.PORKBUN_API_KEY || !env.PORKBUN_SECRET_KEY) throw publicError(503, 'not configured');
  q = cleanLabel(q);
  const tlds = (env.DOMAIN_TLDS || 'co.uk,uk,com').split(',').map(s => s.trim()).filter(Boolean);

  // "acme" -> acme + each TLD; "acme.com" -> acme.com first, then the rest
  let label = q, typed = null;
  const dot = q.indexOf('.');
  if (dot > 0) { label = q.slice(0, dot); typed = q; }
  if (!/^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$/.test(label)) throw publicError(400, 'invalid name');
  if (typed && !/^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(typed)) throw publicError(400, 'invalid name');

  const names = [];
  if (typed) names.push(typed);
  for (const t of tlds) { const d = label + '.' + t; if (!names.includes(d)) names.push(d); }
  names.splice(8);

  const cache = caches.default;
  const results = {};
  const missing = [];
  await Promise.all(names.map(async d => {
    const hit = await cache.match(cacheKey('domain', d));
    if (hit) results[d] = await hit.json(); else missing.push(d);
  }));

  if (missing.length) {
    const resp = await fetch(PORKBUN_HOST + '/domain/checkDomain', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-API-Key': env.PORKBUN_API_KEY,
        'X-Secret-API-Key': env.PORKBUN_SECRET_KEY
      },
      body: JSON.stringify({ domains: missing })
    });
    const data = await resp.json().catch(() => ({}));
    if (data.status !== 'SUCCESS') {
      if (resp.status === 429 || data.code === 'RATE_LIMIT_EXCEEDED') throw publicError(429, 'busy');
      throw publicError(502, 'unavailable');
    }
    for (const [d, r] of Object.entries(data.domains || {})) {
      // Porkbun's own USD prices are never passed on; customer prices are worked out below.
      const out = { available: r.avail === 'yes', premium: r.premium === 'yes' };
      results[d] = out;
      ctx.waitUntil(cache.put(cacheKey('domain', d), cacheable(out, DOMAIN_CACHE_SECONDS)));
    }
    for (const d of data.unresolved || []) results[d] = { unknown: true };
    for (const inv of data.invalid || []) {
      const d = inv.domain || inv.name;
      if (d) results[d] = { unsupported: true };
    }
  }

  const prices = await priceBook(env, ctx).catch(err => { console.log('pricing unavailable:', err.message); return null; });
  return {
    query: q,
    results: names.map(d => {
      const r = { domain: d, ...(results[d] || { unknown: true }) };
      if (r.available && !r.premium && prices) {
        const p = prices[d.slice(d.indexOf('.') + 1)];
        if (p) r.price = p;
      }
      return r;
    })
  };
}

/*
 * Customer price, in whole pounds including VAT:
 *   Porkbun USD price + markup -> GBP at today's rate -> + VAT -> round up to the pound, minimum £10.
 * Markup, VAT and minimum come from wrangler vars so they can change without code edits.
 */
function customerPrice(usd, rate, env) {
  const markup = Number(env.PRICE_MARKUP || 1.3), vat = Number(env.PRICE_VAT || 1.2), min = Number(env.PRICE_MIN_GBP || 10);
  const n = Number(usd);
  if (!(n > 0) || !(rate > 0)) return null;
  return Math.max(min, Math.ceil(n * markup * rate * vat - 1e-9));
}

async function cachedJson(kind, url, init, ctx) {
  const key = cacheKey(kind, 'all');
  const hit = await caches.default.match(key);
  if (hit) return hit.json();
  const resp = await fetch(url, init);
  if (!resp.ok) throw new Error(kind + ' ' + resp.status);
  const data = await resp.json();
  ctx.waitUntil(caches.default.put(key, cacheable(data, PRICE_CACHE_SECONDS)));
  return data;
}

async function priceBook(env, ctx) {
  const [list, fx] = await Promise.all([
    cachedJson('pricelist', PORKBUN_HOST + '/pricing/get', { method: 'POST' }, ctx)
      .then(d => { if (d.status !== 'SUCCESS') throw new Error('price list'); return d; }),
    cachedJson('fx', FX_URL, {}, ctx)
  ]);
  const rate = fx && fx.rates && Number(fx.rates.GBP);
  if (!(rate > 0.3 && rate < 2)) throw new Error('bad rate');
  const out = {};
  for (const [tld, p] of Object.entries(list.pricing || {})) {
    const first = customerPrice(p.registration, rate, env);
    const renew = customerPrice(p.renewal, rate, env);
    if (first && renew) out[tld] = { first, renew };
  }
  return out;
}

/* ---------------------------------------------------------------- broadband */

let icukToken = null; // { value, expires } — reused while this Worker instance lives

async function icukAuth(env) {
  if (!env.ICUK_API_USER || !env.ICUK_API_PASS) throw publicError(503, 'not configured');
  if (icukToken && icukToken.expires > Date.now() + 30000) return icukToken.value;
  const user = String(env.ICUK_API_USER).trim(), pass = String(env.ICUK_API_PASS).trim();
  const resp = await fetch(ICUK_RELAY + '?p=token', {
    method: 'POST',
    headers: { 'X-Icuk-Auth': 'Basic ' + btoa(user + ':' + pass), 'Accept': 'application/json' }
  });
  const raw = await resp.text();
  let data = {}; try { data = JSON.parse(raw); } catch (e) {}
  if (!resp.ok || !data.access_token) { const e = publicError(502, 'unavailable'); e.debug = 'token ' + resp.status + ' ' + raw.slice(0, 200); throw e; }
  icukToken = { value: data.access_token, expires: Date.now() + (Number(data.expires_in) || 600) * 1000 };
  return icukToken.value;
}

async function icuk(env, query, init = {}) {
  const token = await icukAuth(env);
  const send = () => fetch(ICUK_RELAY + '?' + query, {
    ...init,
    headers: { 'Accept': 'application/json', 'X-Icuk-Auth': 'Bearer ' + token, ...(init.headers || {}) }
  });
  let resp = await send().catch(() => null);
  if (!resp || resp.status >= 500) {            // ICUK occasionally hiccups: one retry
    await new Promise(r => setTimeout(r, 400));
    resp = await send();
  }
  const raw = await resp.text();
  let data = null; try { data = JSON.parse(raw); } catch (e) {}
  if (resp.status === 401) icukToken = null;
  if (!resp.ok || !data) { const e = publicError(502, 'unavailable'); e.debug = query + ' ' + resp.status + ' ' + raw.slice(0, 1500); throw e; }
  return data;
}

function normalisePostcode(p) {
  p = String(p).toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (!/^[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2}$/.test(p)) return null;
  return p.slice(0, -3) + ' ' + p.slice(-3);
}

async function addresses(postcode, env, ctx) {
  const pc = normalisePostcode(postcode);
  if (!pc) throw publicError(400, 'invalid postcode');
  const key = cacheKey('addr', pc);
  const hit = await caches.default.match(key);
  if (hit) return hit.json();

  const data = await icuk(env, 'p=address&pc=' + encodeURIComponent(pc.replace(' ', '')));
  const list = (data.addresses || []).map(a => ({
    label: [a.organisation_name, a.sub_premises, a.premises_name,
            [a.thoroughfare_number, a.thoroughfare_name].filter(Boolean).join(' '), a.locality, a.post_town]
      .filter(Boolean).join(', '),
    sort: (a.thoroughfare_name || '') + ' ' + (a.thoroughfare_number ? String(a.thoroughfare_number).padStart(6, '0') : 'zzzzzz') + ' ' + (a.organisation_name || '') + (a.premises_name || '') + (a.sub_premises || ''),
    address: a
  })).sort((x, y) => x.sort.localeCompare(y.sort, 'en', { numeric: true })).map(({ sort, ...rest }) => rest);
  const out = { postcode: pc, addresses: list };
  ctx.waitUntil(caches.default.put(key, cacheable(out, BROADBAND_CACHE_SECONDS)));
  return out;
}

// Group ICUK's per-carrier rows into the handful of options a customer cares about
const TECH = [
  { key: 'fttpod', name: 'Full fibre on demand', note: 'Can be built to order, usually with a one-off installation charge', match: t => /FTTPOD|ON\s*DEMAND/i.test(t) },
  { key: 'fttp',  name: 'Full fibre',            note: 'Fibre all the way to the building',    match: t => /FTTP/i.test(t) },
  { key: 'gfast', name: 'Ultrafast (G.fast)',    note: 'Fibre to the cabinet, boosted',       match: t => /G\.?FAST|SOGFAST/i.test(t) },
  { key: 'sogea', name: 'Superfast fibre',       note: 'Fibre to the cabinet (SOGEA / FTTC)', match: t => /SOGEA|FTTC/i.test(t) },
  { key: 'adsl',  name: 'Standard broadband',    note: 'Copper (ADSL)',                       match: t => /ADSL|LLU|ANNEX/i.test(t) }
];
// Shown in this order: what a customer can simply order first, built-to-order last
const ORDER = ['fttp', 'gfast', 'sogea', 'adsl', 'fttpod'];

function speed(v) {
  if (v == null || v === '') return null;
  const nums = (String(v).match(/[\d.]+/g) || []).map(Number).filter(n => n > 0 && n <= 10000); // ICUK uses 2147483647 as a dummy
  return nums.length ? Math.max(...nums) : null;
}

function summarise(products) {
  const best = {};
  for (const p of products || []) {
    if (!p || !p.availability) continue;
    const tech = TECH.find(t => t.match(String(p.technology || '') + ' ' + String(p.name || '')));
    if (!tech) continue;
    const down = speed(p.speed_range ?? p.likely_down_speed);
    const up = speed(p.speed_range_up ?? p.likely_up_speed);
    const cur = best[tech.key] || { key: tech.key, name: tech.name, note: tech.note, down: null, up: null };
    if (down != null && (cur.down == null || down > cur.down)) cur.down = down;
    if (up != null && (cur.up == null || up > cur.up)) cur.up = up;
    best[tech.key] = cur;
  }
  return ORDER.map(k => best[k]).filter(Boolean);
}

async function availability(body, env, ctx) {
  let key, data;
  if (body && body.address && typeof body.address === 'object') {
    const a = body.address;
    const id = a.nad_key || a.uprn || JSON.stringify(a);
    key = cacheKey('avail', String(id));
    const hit = await caches.default.match(key);
    if (hit) return hit.json();
    data = await icuk(env, 'p=availability', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(a)
    });
  } else {
    const pc = normalisePostcode(body && body.postcode);
    if (!pc) throw publicError(400, 'invalid postcode');
    key = cacheKey('availpc', pc);
    const hit = await caches.default.match(key);
    if (hit) return hit.json();
    data = await icuk(env, 'p=availability&pc=' + encodeURIComponent(pc.replace(' ', '')));
  }
  const out = { options: summarise(data.products) };
  ctx.waitUntil(caches.default.put(key, cacheable(out, BROADBAND_CACHE_SECONDS)));
  return out;
}

/* ------------------------------------------------------------------ helpers */

async function allowed(limiter, request) {
  if (!limiter) return true;
  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const { success } = await limiter.limit({ key: ip });
  return success;
}

function cacheKey(kind, id) {
  return new Request('https://check.hitchin.digital/__cache/v3/' + kind + '/' + encodeURIComponent(id));
}

function cacheable(obj, seconds) {
  return new Response(JSON.stringify(obj), {
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=' + seconds }
  });
}

function corsHeaders(origin) {
  const h = { 'Vary': 'Origin' };
  if (origin && ALLOWED_ORIGIN.test(origin)) {
    h['Access-Control-Allow-Origin'] = origin;
    h['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS';
    h['Access-Control-Allow-Headers'] = 'Content-Type';
    h['Access-Control-Max-Age'] = '86400';
  }
  return h;
}

function json(obj, status, headers) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...headers }
  });
}

function publicError(status, message) {
  const e = new Error(message);
  e.status = status;
  e.publicMessage = message;
  return e;
}
