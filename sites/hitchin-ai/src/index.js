/*
 * hitchin.ai Worker: serves the static site, and handles the contact form.
 *
 * POST /api/contact  {name, email, business-name, phone, message, website(honeypot)}
 *   -> emails the enquiry to hello@hitchin.group via Cloudflare Email Routing
 *      (send_email binding CONTACT; the destination must be a verified Email Routing address).
 * Everything else is served from ./public by the assets binding.
 */
import { EmailMessage } from 'cloudflare:email';

const FROM = 'website@hitchin.ai';
const TO = 'hello@hitchin.group';
const FALLBACK = 'Sorry, your message could not be sent.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.)?hitchin\.ai|hitchin-ai\.hitchindigital\.workers\.dev)$/;

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

// Header-safe text: no line breaks, limited length
const oneLine = (v, max) => String(v || '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v || '').replace(/\r\n?/g, '\n').trim().slice(0, max);

function mime({ name, email, business, phone, message }) {
  const date = new Date().toUTCString().replace('GMT', '+0000');
  const id = `<${crypto.randomUUID()}@hitchin.ai>`;
  const subject = `Hitchin AI enquiry from ${name}${business ? ` (${business})` : ''}`;
  const body = [
    'New enquiry from the Hitchin AI website (hitchin.ai).',
    '',
    `Name:      ${name}`,
    `Business:  ${business || '-'}`,
    `Email:     ${email}`,
    `Phone:     ${phone || '-'}`,
    '',
    'What they would like AI to help with:',
    '',
    message,
    '',
    '-- ',
    'Reply to this email to answer them directly.',
  ].join('\n').replace(/\n/g, '\r\n');
  // UTF-8, quoted-printable-free: base64 body keeps any characters safe
  const b64 = btoa(String.fromCharCode(...new TextEncoder().encode(body))).replace(/.{76}/g, '$&\r\n');
  const encSubject = `=?UTF-8?B?${btoa(String.fromCharCode(...new TextEncoder().encode(subject)))}?=`;
  return [
    `From: "Hitchin AI website" <${FROM}>`,
    `To: ${TO}`,
    `Reply-To: ${email}`,
    `Subject: ${encSubject}`,
    `Date: ${date}`,
    `Message-ID: ${id}`,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: base64',
    '',
    b64,
  ].join('\r\n');
}

async function contact(request, env) {
  const origin = request.headers.get('origin');
  if (origin && !ALLOWED_ORIGIN.test(origin)) { console.log('blocked origin', origin); return json({ error: FALLBACK }, 403); }
  if (env.CONTACT_LIMIT) {
    const ip = request.headers.get('cf-connecting-ip') || 'unknown';
    const { success } = await env.CONTACT_LIMIT.limit({ key: ip });
    if (!success) return json({ error: 'Too many messages in a short time. Please wait a minute and try again.' }, 429);
  }
  let d;
  try { d = await request.json(); } catch { return json({ error: FALLBACK }, 400); }
  if (oneLine(d.website, 200)) return json({ ok: true });         // honeypot: quietly accept bots

  const f = {
    name: oneLine(d.name, 120),
    email: oneLine(d.email, 160),
    business: oneLine(d['business-name'], 160),
    phone: oneLine(d.phone, 40),
    message: multiLine(d.message, 4000),
  };
  if (!f.name || !f.message) return json({ error: 'Please add your name and a short message.' }, 400);
  if (!/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(f.email)) return json({ error: 'Please check your email address.' }, 400);

  if (!env.CONTACT) return json({ error: FALLBACK }, 503);
  try {
    await env.CONTACT.send(new EmailMessage(FROM, TO, mime(f)));
  } catch (err) {
    console.log('send failed:', err && err.message);
    return json({ error: FALLBACK }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/contact') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return contact(request, env);
    }
    if (url.hostname === 'www.hitchin.ai') {
      url.hostname = 'hitchin.ai';
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
