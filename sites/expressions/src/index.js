/*
 * Expressions Photography Worker
 *  - POST /api/enquiry : emails the contact form through Cloudflare Email Routing (send_email binding ENQUIRY).
 *  - GET /api/instagram : latest Instagram posts for the home page (needs the IG_TOKEN secret; cached for an hour).
 *  - Old WordPress feed and category URLs : 301 to the journal.
 *  - Everything else: static files from ./public (the Worker only runs for the routes listed in wrangler.jsonc).
 *
 * PREVIEW: messages go to hello@hitchin.group. At launch, set TO to Dennis's verified address.
 */
import { EmailMessage } from 'cloudflare:email';

const FROM = 'website@hitchin.ai';           // an address on a domain with Email Routing enabled in this account
const TO = 'hello@hitchin.group';            // must be a verified Email Routing destination
const SITE = 'Expressions Photography';
const FALLBACK = 'Sorry, your message could not be sent. Please try again later.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.)?expressionsbyda\.com|expressions\.hitchin\.build|expressions\.hitchindigital\.workers\.dev)$/;
const TOPICS = ['A general question', 'A photograph on the site', 'A journal story', 'Something else'];

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v ?? '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const b64 = s => { const b = new TextEncoder().encode(s); let bin = ''; for (const x of b) bin += String.fromCharCode(x); return btoa(bin); };

function mime(f) {
  const subject = `${SITE} website: ${f.topic} from ${f.name}`;
  const body = [
    `New message from the ${SITE} website.`,
    '',
    `Name:   ${f.name}`,
    `Email:  ${f.email}`,
    `About:  ${f.topic}`,
    '',
    'Message:',
    '',
    f.message,
    '',
    '-- ',
    'Reply to this email to answer them directly.',
  ].join('\n').replace(/\n/g, '\r\n');
  return [
    `From: "${SITE} website" <${FROM}>`,
    `To: ${TO}`,
    `Reply-To: ${f.email}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`,
    `Date: ${new Date().toUTCString().replace('GMT', '+0000')}`,
    `Message-ID: <${crypto.randomUUID()}@hitchin.ai>`,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: base64',
    '',
    b64(body).replace(/.{76}/g, '$&\r\n'),
  ].join('\r\n');
}

async function enquiry(request, env) {
  const origin = request.headers.get('origin');
  if (origin && !ALLOWED_ORIGIN.test(origin)) return json({ error: FALLBACK }, 403);
  if (env.ENQUIRY_LIMIT) {
    const { success } = await env.ENQUIRY_LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || 'unknown' });
    if (!success) return json({ error: 'Too many messages in a short time. Please wait a minute and try again.' }, 429);
  }
  let d;
  try { d = await request.json(); } catch { return json({ error: FALLBACK }, 400); }
  // Spam traps: hidden honeypot field, or a form filled in impossibly fast. Quietly accept.
  if (oneLine(d.website, 200) || (Number(d.elapsed) > 0 && Number(d.elapsed) < 2500)) return json({ ok: true });

  const f = {
    name: oneLine(d.name, 120), email: oneLine(d.email, 160),
    topic: TOPICS.includes(d.topic) ? d.topic : TOPICS[0], message: multiLine(d.message, 5000),
  };
  if (!f.name || !f.message) return json({ error: 'Please fill in your name and a short message.' }, 400);
  if (!/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(f.email)) return json({ error: 'Please check your email address.' }, 400);

  if (!env.ENQUIRY) return json({ error: FALLBACK }, 503);
  try {
    await env.ENQUIRY.send(new EmailMessage(FROM, TO, mime(f)));
  } catch (err) {
    console.log('send failed:', err && err.message);
    return json({ error: FALLBACK }, 502);
  }
  return json({ ok: true });
}

async function instagram(request, env, ctx) {
  const empty = json({ posts: [] });
  if (!env.IG_TOKEN) return empty;
  const cache = caches.default, key = new Request(new URL('/api/instagram', request.url).toString());
  const hit = await cache.match(key);
  if (hit) return hit;
  try {
    const r = await fetch(`https://graph.instagram.com/me/media?fields=id,media_type,media_url,thumbnail_url,permalink,caption&limit=12&access_token=${encodeURIComponent(env.IG_TOKEN)}`);
    if (!r.ok) { console.log('instagram', r.status); return empty; }
    const d = await r.json();
    const posts = (d.data || []).map(p => ({ image: p.media_type === 'VIDEO' ? p.thumbnail_url : p.media_url, permalink: p.permalink, caption: p.caption || '' }))
      .filter(p => p.image && /^https:\/\/[^/]+\.(cdninstagram\.com|fbcdn\.net)\//.test(p.image) && /^https:\/\/www\.instagram\.com\//.test(p.permalink));
    const res = new Response(JSON.stringify({ posts }), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
    ctx.waitUntil(cache.put(key, res.clone()));
    return res;
  } catch (err) { console.log('instagram failed', err && err.message); return empty; }
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/enquiry') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return enquiry(request, env);
    }
    if (url.pathname === '/api/instagram') return instagram(request, env, ctx);
    if (url.hostname === 'www.expressionsbyda.com') {
      url.hostname = 'expressionsbyda.com';
      return Response.redirect(url.toString(), 301);
    }
    if (/^\/(journal\/)?feed\/?|^\/category\//.test(url.pathname)) return Response.redirect(new URL('/journal/', url.origin).toString(), 301);
    return env.ASSETS.fetch(request);
  },
};
