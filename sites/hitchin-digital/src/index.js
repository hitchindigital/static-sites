/*
 * Hitchin Digital Worker: serves the static site from ./public and handles the enquiry form.
 *
 * POST /api/contact  JSON {name, company, email, phone, services, existing_website, message, website(honeypot)}
 *   1. Postmark (preferred): sends from SENDER (a hitchin.digital address) using the POSTMARK_TOKEN secret.
 *      The secret is set in Cloudflare (Workers > hitchin-digital > Settings > Variables and Secrets), never in this repo.
 *   2. Fallback: if the secret isn't set, or Postmark rejects the message, it goes via Cloudflare Email Routing
 *      from website@hitchin.ai, so an enquiry is never lost.
 * Preview hosts (new.hitchin.digital, *.workers.dev) are sent with X-Robots-Tag: noindex.
 */
import { EmailMessage } from 'cloudflare:email';
import { enquiryHtml } from './email.js';

const BRAND = 'Hitchin Digital';
const FALLBACK_FROM = 'website@hitchin.ai';
const DEFAULT_TO = 'hello@hitchin.group';
const DEFAULT_SENDER = 'website@hitchin.digital';
const EMAIL_BRAND = { name: BRAND, brand: '#6EAFE0', deep: '#2B6A9B', tint: '#E3F0FA', onBrand: '#F5F4EE', cream: '#F5F4EE',
  ink: '#4A4847', inkDeep: '#2A2827', muted: '#6B6866', line: '#E2E0D6' };
const CANONICAL = 'hitchin.digital';
const FALLBACK = 'Sorry, your message could not be sent.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.|new\.)?hitchin\.digital|hitchin-digital\.hitchindigital\.workers\.dev)$/;
const PREVIEW_HOST = /^(new\.hitchin\.digital|.*\.workers\.dev)$/;

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v || '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v || '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));

const subjectFor = (f) => `${BRAND} enquiry from ${f.name}${f.company ? ` (${f.company})` : ''}`;
const bodyFor = (f, host) => [
    `New enquiry from the ${BRAND} website (${host}).`,
    '',
    `Name:      ${f.name}`,
    `Company:   ${f.company || '-'}`,
    `Email:     ${f.email}`,
    `Phone:     ${f.phone || '-'}`,
    `Services:  ${f.services || '-'}`,
    `Website:   ${f.site || '-'}`,
    '',
    'About their project:',
    '',
    f.message,
    '',
    '-- ',
    'Reply to this email to answer them directly.',
  ].join('\n');

function emailMeta(f, host, request) {
  let page = '';
  try { const r = new URL(request.headers.get('referer') || ''); if (r.hostname === host) page = r.pathname; } catch {}
  let when;
  try { when = new Date().toLocaleString('en-GB', { timeZone: 'Europe/London', weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' }); }
  catch { when = new Date().toUTCString(); }
  return { subject: subjectFor(f), host, page, when, logo: `https://${host}/assets/img/logo.png` };
}

function mime(f, host, from, to, html) {
  const subject = subjectFor(f);
  const body = bodyFor(f, host).replace(/\n/g, '\r\n');
  const boundary = 'hd-' + crypto.randomUUID();
  return [
    `From: "${BRAND} website" <${from}>`,
    `To: ${to}`,
    `Reply-To: ${f.email}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`,
    `Date: ${new Date().toUTCString().replace('GMT', '+0000')}`,
    `Message-ID: <${crypto.randomUUID()}@${from.split('@')[1]}>`,
    'MIME-Version: 1.0',
    `Content-Type: multipart/alternative; boundary="${boundary}"`,
    '',
    `--${boundary}`,
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: base64',
    '',
    b64(body).replace(/.{76}/g, '$&\r\n'),
    `--${boundary}`,
    'Content-Type: text/html; charset=UTF-8',
    'Content-Transfer-Encoding: base64',
    '',
    b64(html).replace(/.{76}/g, '$&\r\n'),
    `--${boundary}--`,
    '',
  ].join('\r\n');
}

async function contact(request, env, host) {
  const origin = request.headers.get('origin');
  if (origin && !ALLOWED_ORIGIN.test(origin)) return json({ error: FALLBACK }, 403);
  if (env.CONTACT_LIMIT) {
    const { success } = await env.CONTACT_LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || 'unknown' });
    if (!success) return json({ error: 'Too many messages in a short time. Please wait a minute and try again.' }, 429);
  }
  let d;
  try { d = await request.json(); } catch { return json({ error: FALLBACK }, 400); }
  if (oneLine(d.website, 200)) return json({ ok: true }); // honeypot: quietly accept bots

  const f = {
    name: oneLine(d.name, 120),
    company: oneLine(d.company, 160),
    email: oneLine(d.email, 160),
    phone: oneLine(d.phone, 40),
    services: oneLine(d.services, 300),
    site: oneLine(d.existing_website, 200),
    message: multiLine(d.message, 4000),
  };
  if (!f.name || !f.message) return json({ error: 'Please add your name and a little about your project.' }, 400);
  if (!/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(f.email)) return json({ error: 'Please check your email address.' }, 400);
  const to = env.ENQUIRY_TO || DEFAULT_TO;
  const meta = emailMeta(f, host, request);
  const html = enquiryHtml(f, meta, EMAIL_BRAND);
  if (env.POSTMARK_TOKEN) {
    try {
      const r = await fetch('https://api.postmarkapp.com/email', {
        method: 'POST',
        headers: { 'Accept': 'application/json', 'Content-Type': 'application/json', 'X-Postmark-Server-Token': env.POSTMARK_TOKEN },
        body: JSON.stringify({
          From: `${BRAND} website <${env.SENDER || DEFAULT_SENDER}>`,
          To: to,
          ReplyTo: f.email,
          Subject: subjectFor(f),
          TextBody: bodyFor(f, host),
          HtmlBody: html,
          TrackOpens: false,
          TrackLinks: 'None',
          Tag: 'website-enquiry',
          MessageStream: env.POSTMARK_STREAM || 'outbound',
        }),
      });
      const res = await r.json().catch(() => ({}));
      if (r.ok && res.ErrorCode === 0) return json({ ok: true, via: 'postmark' });
      console.log('postmark failed:', r.status, res.ErrorCode, res.Message);
    } catch (err) {
      console.log('postmark error:', err && err.message);
    }
  }
  // Fallback: Cloudflare Email Routing
  if (!env.CONTACT) return json({ error: FALLBACK }, 503);
  try {
    await env.CONTACT.send(new EmailMessage(FALLBACK_FROM, DEFAULT_TO, mime(f, host, FALLBACK_FROM, DEFAULT_TO, html)));
  } catch (err) {
    console.log('send failed:', err && err.message);
    return json({ error: FALLBACK }, 502);
  }
  return json({ ok: true, via: env.POSTMARK_TOKEN ? 'backup (postmark refused)' : 'backup (no postmark key)' });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === 'www.' + CANONICAL) {
      url.hostname = CANONICAL;
      return Response.redirect(url.toString(), 301);
    }
    if (url.pathname === '/api/contact') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return contact(request, env, url.hostname);
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    if (PREVIEW_HOST.test(url.hostname)) out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    if (url.pathname.startsWith('/assets/') && res.ok) out.headers.set('Cache-Control', 'public, max-age=86400');
    out.headers.set('X-Content-Type-Options', 'nosniff');
    out.headers.set('Referrer-Policy', 'strict-origin-when-cross-origin');
    return out;
  },
};
