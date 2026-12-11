/*
 * Hitchin Digital Worker: serves the static site from ./public and handles the enquiry form.
 *
 * POST /api/contact  JSON {name, company, email, phone, services, existing_website, message, website(honeypot)}
 *   -> emails the enquiry to TO via Cloudflare Email Routing (send_email binding CONTACT).
 *      FROM must be on a zone with Email Routing enabled; hitchin.ai already is, and hitchin.digital's
 *      own mail (MX) is left untouched. The TO address must be a verified Email Routing destination.
 * Preview hosts (new.hitchin.digital, *.workers.dev) are sent with X-Robots-Tag: noindex.
 */
import { EmailMessage } from 'cloudflare:email';

const BRAND = 'Hitchin Digital';
const FROM = 'website@hitchin.ai';
const TO = 'hello@hitchin.group';
const CANONICAL = 'hitchin.digital';
const FALLBACK = 'Sorry, your message could not be sent.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.|new\.)?hitchin\.digital|hitchin-digital\.hitchindigital\.workers\.dev)$/;
const PREVIEW_HOST = /^(new\.hitchin\.digital|.*\.workers\.dev)$/;

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v || '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v || '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const b64 = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));

function mime(f, host) {
  const subject = `${BRAND} enquiry from ${f.name}${f.company ? ` (${f.company})` : ''}`;
  const body = [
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
  ].join('\n').replace(/\n/g, '\r\n');
  return [
    `From: "${BRAND} website" <${FROM}>`,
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
  if (!env.CONTACT) return json({ error: FALLBACK }, 503);
  try {
    await env.CONTACT.send(new EmailMessage(FROM, TO, mime(f, host)));
  } catch (err) {
    console.log('send failed:', err && err.message);
    return json({ error: FALLBACK }, 502);
  }
  return json({ ok: true });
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
