/*
 * de Brito Trust Worker
 *  - POST /api/apply : grant application form. Sent through Postmark (Hitchin Digital's account, POSTMARK_TOKEN secret)
 *    to the Trust, plus a short acknowledgement to the applicant. If Postmark is unavailable or refuses, the application
 *    is sent instead through Cloudflare Email Routing to hello@hitchin.group so it is never lost.
 *  - Everything else: static files from ./public (the Worker only runs for /api/*).
 *
 * Recipients: from debritotrust.org the application goes to info@debritotrust.org; from the preview address it goes
 * to hello@hitchin.group. The Postmark sender (SENDER var) must be on a domain verified in Postmark.
 */
import { EmailMessage } from 'cloudflare:email';
import { applicationHtml, ackHtml } from './email.js';

const FALLBACK_FROM = 'website@hitchin.ai';   // a domain with Email Routing enabled in this account
const FALLBACK_TO = 'hello@hitchin.group';    // verified Email Routing destination
const TO_LIVE = 'info@debritotrust.org';
const TO_PREVIEW = 'hello@hitchin.group';
const SITE = 'de Brito Trust';
const FAIL = 'Sorry, your application could not be sent. Please try again, or email info@debritotrust.org.';
const ALLOWED_ORIGIN = /^(https:\/\/((www\.)?debritotrust\.org|debrito\.hitchin\.build|debrito\.hitchindigital\.workers\.dev)|http:\/\/(localhost|127\.0\.0\.1)(:\d+)?)$/;
const isLive = host => /(^|\.)debritotrust\.org$/.test(host);

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v ?? '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').replace(/\n{4,}/g, '\n\n\n').trim().slice(0, max);
const money = v => { const n = Math.round(Number(String(v ?? '').replace(/[^\d.]/g, ''))); return n > 0 && n < 10_000_000 ? n : null; };
const gbp = n => (n == null ? '' : '£' + n.toLocaleString('en-GB'));
const b64 = s => { const b = new TextEncoder().encode(s); let bin = ''; for (const x of b) bin += String.fromCharCode(x); return btoa(bin); };

export const FIELDS = [
  ['org', 'Organisation'], ['name', 'Contact name'], ['email', 'Email'], ['phone', 'Telephone'], ['charity', 'Charity / company no.'],
  ['amount', 'Amount requested'], ['aims', 'Aims and purposes'], ['project', 'The project and how the funds would be used'],
  ['timeframe', 'Timeframe for the funds'], ['more', 'Anything else'],
];

function amountText(f) {
  if (f.min && f.max && f.min !== f.max) return `${gbp(Math.min(f.min, f.max))} – ${gbp(Math.max(f.min, f.max))}`;
  return gbp(f.max || f.min) || 'Not given';
}

function text(f) {
  const v = { ...f, amount: amountText(f) };
  return [
    'New grant application from the de Brito Trust website.', '',
    ...FIELDS.map(([k, l]) => (['aims', 'project', 'more'].includes(k) ? `${l}:\n${v[k] || '-'}\n` : `${(l + ':').padEnd(26)}${v[k] || '-'}`)),
    '', '-- ', `Reply to this email to answer ${f.name} directly.`,
  ].join('\n');
}

async function postmark(env, msg) {
  const r = await fetch('https://api.postmarkapp.com/email', {
    method: 'POST',
    headers: { accept: 'application/json', 'content-type': 'application/json', 'X-Postmark-Server-Token': env.POSTMARK_TOKEN },
    body: JSON.stringify({ MessageStream: env.POSTMARK_STREAM || 'outbound', TrackOpens: false, TrackLinks: 'None', ...msg }),
  });
  if (!r.ok) throw new Error(`postmark ${r.status}: ${(await r.text()).slice(0, 300)}`);
}

function mime(subject, body, html, replyTo) {
  const boundary = 'db-' + crypto.randomUUID();
  const part = (type, s) => [`--${boundary}`, `Content-Type: ${type}; charset=UTF-8`, 'Content-Transfer-Encoding: base64', '',
    b64(s.replace(/\r?\n/g, '\r\n')).replace(/.{76}/g, '$&\r\n')].join('\r\n');
  return [
    `From: "${SITE} website" <${FALLBACK_FROM}>`, `To: ${FALLBACK_TO}`, `Reply-To: ${replyTo}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`, `Date: ${new Date().toUTCString().replace('GMT', '+0000')}`,
    `Message-ID: <${crypto.randomUUID()}@hitchin.ai>`, 'MIME-Version: 1.0',
    `Content-Type: multipart/alternative; boundary="${boundary}"`, '',
    part('text/plain', body), part('text/html', html), `--${boundary}--`, '',
  ].join('\r\n');
}

async function apply(request, env, ctx) {
  const host = new URL(request.url).hostname;
  const origin = request.headers.get('origin');
  if (origin && !ALLOWED_ORIGIN.test(origin)) { console.log('blocked origin:', origin); return json({ error: FAIL }, 403); }
  if (env.APPLY_LIMIT) {
    const { success } = await env.APPLY_LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || 'unknown' });
    if (!success) return json({ error: 'Too many submissions in a short time. Please wait a minute and try again.' }, 429);
  }
  let d;
  try { d = await request.json(); } catch { return json({ error: FAIL }, 400); }
  // Spam traps: hidden honeypot field, or a long form completed impossibly fast. Quietly accept.
  if (oneLine(d.website, 200) || (Number(d.elapsed) > 0 && Number(d.elapsed) < 5000)) return json({ ok: true });

  const f = {
    org: oneLine(d.org, 160), name: oneLine(d.name, 120), email: oneLine(d.email, 160), phone: oneLine(d.phone, 40),
    charity: oneLine(d.charity, 40), min: money(d.min), max: money(d.max),
    aims: multiLine(d.aims, 3000), project: multiLine(d.project, 6000), timeframe: oneLine(d.timeframe, 200), more: multiLine(d.more, 3000),
  };
  if (!f.org || !f.name || !f.aims || !f.project || !f.timeframe) return json({ error: 'Please complete all the required fields.' }, 400);
  if (!/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]{2,}$/.test(f.email)) return json({ error: 'Please check your email address.' }, 400);

  const live = isLive(host);
  const TO = live ? TO_LIVE : TO_PREVIEW;
  const when = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }).format(new Date());
  const view = { ...f, amount: amountText(f) };
  const subject = `Grant application: ${f.org} (${view.amount})`;
  const body = text(f);
  const html = applicationHtml(view, FIELDS, { when, origin: new URL(request.url).origin });
  const replyTo = `${f.name.replace(/[",<>]/g, '')} <${f.email}>`;
  const sender = env.SENDER || 'website@hitchin.digital';

  if (env.POSTMARK_TOKEN) {
    try {
      await postmark(env, { From: `${SITE} website <${sender}>`, To: TO, ReplyTo: replyTo, Subject: subject, TextBody: body, HtmlBody: html, Tag: 'grant-application' });
      // Acknowledgement to the applicant. Deliberately echoes only their name and organisation, never free text.
      const ack = ackHtml({ name: f.name, org: f.org }, new URL(request.url).origin);
      ctx.waitUntil(postmark(env, {
        From: `${SITE} <${sender}>`, To: f.email, ReplyTo: TO_LIVE, Subject: 'We’ve received your application – de Brito Trust',
        TextBody: `Dear ${f.name},\n\nThank you for applying to the de Brito Trust on behalf of ${f.org}. We've received your application and the trustees will be in touch.\n\nSmall grants (£500–£1,000) can be processed between meetings, usually within around eight weeks. Larger requests are considered at the next quarterly board meeting, and decisions are usually given within a month of that meeting.\n\nIf you have any questions, just reply to this email or call 01909 388798.\n\nWith best wishes,\nThe de Brito Trust\nRegistered charity no. 1125788`,
        HtmlBody: ack, Tag: 'grant-acknowledgement',
      }).catch(err => console.log('ack failed:', err.message)));
      return json({ ok: true });
    } catch (err) {
      console.log(err.message);
    }
  }
  if (!env.APPLY_FALLBACK) return json({ error: FAIL }, 503);
  try {
    const flag = live ? '[Forward to de Brito Trust] ' : '';
    await env.APPLY_FALLBACK.send(new EmailMessage(FALLBACK_FROM, FALLBACK_TO, mime(flag + subject, body, html, replyTo)));
  } catch (err) {
    console.log('fallback failed:', err && err.message);
    return json({ error: FAIL }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/apply') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return apply(request, env, ctx);
    }
    if (url.hostname === 'www.debritotrust.org') { url.hostname = 'debritotrust.org'; return Response.redirect(url.toString(), 301); }
    return env.ASSETS.fetch(request);
  },
};
