/*
 * Full Fat Audio Worker
 *  - POST /api/enquiry : emails the contact form through Cloudflare Email Routing (send_email binding ENQUIRY).
 *  - Everything else is served as static files from ./public (the Worker only runs for /api/*).
 *    Old fullfataudio.com URLs are redirected by public/_redirects.
 *
 * PREVIEW: enquiries go to hello@hitchin.group. At launch, set TO (and wrangler.jsonc destination_address)
 * to the client's verified address, e.g. dave@fullfataudio.com.
 */
import { EmailMessage } from 'cloudflare:email';

const FROM = 'website@hitchin.ai';           // an address on a domain with Email Routing enabled in this account
const TO = 'hello@hitchin.group';            // must be a verified Email Routing destination
const SITE = 'Full Fat Audio';
const FALLBACK = 'Your enquiry could not be sent. Please email dave@fullfataudio.com instead.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.)?fullfataudio\.com|ffa\.hitchin\.build|full-fat-audio\.hitchindigital\.workers\.dev)$/;

const TYPES = { sales: 'Sales and product advice', service: 'Service and technical', dealer: 'Becoming a dealer', other: 'Something else' };

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v ?? '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const b64 = s => { const b = new TextEncoder().encode(s); let bin = ''; for (const x of b) bin += String.fromCharCode(x); return btoa(bin); };

function mime(f) {
  const subject = `${SITE} website: ${f.type} enquiry from ${f.name}${f.company ? ` (${f.company})` : ''}`;
  const body = [
    `New enquiry from the ${SITE} website.`,
    '',
    `Type:        ${f.type}`,
    `Name:        ${f.name}`,
    `Company:     ${f.company || '-'}`,
    `Email:       ${f.email}`,
    `Phone:       ${f.phone || '-'}`,
    `Country:     ${f.country || '-'}`,
    `Model:       ${f.model || '-'}`,
    ...(f.serial ? [`Serial no.:  ${f.serial}`] : []),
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
    type: TYPES[d.type] || TYPES.other,
    name: oneLine(d.name, 120), company: oneLine(d.company, 120), email: oneLine(d.email, 160), phone: oneLine(d.phone, 40),
    country: oneLine(d.country, 80), model: oneLine(d.model, 40).toUpperCase().replace(/-(?=HD|G3|DSP)/g, ' '),
    serial: oneLine(d.serial, 60), message: multiLine(d.message, 4000),
  };
  if (!f.name || !f.message) return json({ error: 'Please add your name and a message.' }, 400);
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

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/enquiry') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return enquiry(request, env);
    }
    if (url.hostname === 'fullfataudio.com') {
      url.hostname = 'www.fullfataudio.com';
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
