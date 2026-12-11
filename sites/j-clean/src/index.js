/*
 * J-Clean Worker
 *  - POST /api/enquiry : emails the quote/enquiry form. Sent through Postmark as website@j-clean.co.uk when the
 *    POSTMARK_TOKEN secret is set (Hitchin Digital's Postmark account); otherwise, or if Postmark fails, through
 *    Cloudflare Email Routing (send_email binding ENQUIRY) as website@hitchin.ai.
 *  - Old j-clean.co.uk .php URLs : 301 to their new pages (keeps links and search rankings at launch).
 *  - Everything else: static files from ./public (the Worker only runs for the routes listed in wrangler.jsonc).
 *
 * Enquiries from j-clean.co.uk go to info@j-clean.co.uk; from the preview address they go to hello@hitchin.group.
 * Both must be verified Email Routing destination addresses in the Cloudflare account.
 * Do NOT enable Email Routing on the j-clean.co.uk zone itself: it would replace the Google Workspace MX records.
 */
import { EmailMessage } from 'cloudflare:email';
import NEWS from './legacy-news.json';
import IMAGES from './legacy-images.json';
import PATHS from './legacy-paths.json';
import { enquiryHtml } from './email.js';

const FROM = 'website@hitchin.ai';           // fallback sender: a domain with Email Routing enabled in this account
const PM_FROM = 'J-Clean website <website@j-clean.co.uk>';   // Postmark sender (j-clean.co.uk verified in Postmark)
const TO_LIVE = 'info@j-clean.co.uk';        // must be a verified Email Routing destination
const TO_PREVIEW = 'hello@hitchin.group';
const recipient = host => (/(^|\.)j-clean\.co\.uk$/.test(host) ? TO_LIVE : TO_PREVIEW);
const SITE = 'J-Clean';
const FALLBACK = 'Sorry, your message could not be sent.';
const ALLOWED_ORIGIN = /^https:\/\/((www\.)?j-clean\.co\.uk|jclean\.hitchin\.build|j-clean\.hitchindigital\.workers\.dev)$/;

const SERVICES = {
  'carpet-cleaning': 'Carpet cleaning (hot water extraction)',
  'rug-cleaning': 'Rug cleaning', 'upholstery-cleaning': 'Upholstery cleaning', 'leather-cleaning': 'Leather cleaning & reconditioning',
  'spot-stain-removal': 'Spot & stain removal', 'scotchgard-protection': 'Scotchgard protection', other: 'Something else',
};

const LEGACY = {
  '/index.php': '/', '/index.html': '/', '/about.php': '/about/', '/services.php': '/services/', '/gallery.php': '/gallery/',
  '/news.php': '/news/', '/testimonials.php': '/testimonials/', '/contact.php': '/contact/', '/carpet-cleaning-herts.php': '/carpet-cleaning-herts/',
  '/jclean-care-kit.php': '/services/', '/terms.php': '/terms/', '/privacy.php': '/privacy/',
};
const LEGACY_SERVICES = {
  service10: 'carpet-cleaning', service11: 'carpet-cleaning', service12: 'rug-cleaning', service13: 'upholstery-cleaning',
  service14: 'leather-cleaning', service15: 'spot-stain-removal', service16: 'scotchgard-protection',
};
const LEGACY_GALLERY = { 1: 'before-after', 2: 'at-work', 3: 'general', 4: 'history' };

function legacyRedirect(url) {
  const p = url.pathname.toLowerCase();
  const id = url.searchParams.get('id') || '';
  let to = LEGACY[p] || PATHS[url.pathname];
  if (p === '/services-detail.php') to = LEGACY_SERVICES[id] ? `/services/${LEGACY_SERVICES[id]}/` : '/services/';
  if (p === '/gallery-view.php') to = '/gallery/' + (LEGACY_GALLERY[id] ? '#' + LEGACY_GALLERY[id] : '');
  if (p === '/news-story.php') to = NEWS[id] || '/news/';
  if (p.startsWith('/images/')) {
    let key = p;
    try { key = decodeURIComponent(p).toLowerCase(); } catch {}
    to = IMAGES[key] || IMAGES[key.replace(/\+/g, ' ')];
  }
  if (!to) return null;
  return Response.redirect(new URL(to, url.origin).toString(), 301);
}

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const oneLine = (v, max) => String(v ?? '').replace(/[\r\n\t]+/g, ' ').replace(/\s{2,}/g, ' ').trim().slice(0, max);
const multiLine = (v, max) => String(v ?? '').replace(/\r\n?/g, '\n').trim().slice(0, max);
const b64 = s => { const b = new TextEncoder().encode(s); let bin = ''; for (const x of b) bin += String.fromCharCode(x); return btoa(bin); };

function content(f) {
  const subject = `${SITE} website enquiry: ${f.name}${f.town ? ` (${f.town})` : ''}`;
  const text = [
    `New quote / enquiry from the ${SITE} website.`,
    '',
    `Name:        ${f.name}`,
    `Telephone:   ${f.phone}`,
    `Email:       ${f.email}`,
    `Town:        ${f.town}`,
    `Postcode:    ${f.postcode || '-'}`,
    `For a:       ${f.property || '-'}`,
    `Services:    ${f.services.length ? f.services.join(', ') : '-'}`,
    `Best time:   ${f.besttime || '-'}`,
    '',
    'Message:',
    '',
    f.message,
    '',
    '-- ',
    'Reply to this email to answer them directly.',
  ].join('\n');
  return { subject, text };
}

function mime(f, TO, html) {
  const { subject, text } = content(f);
  const boundary = 'jc-' + crypto.randomUUID();
  const part = (type, s) => [`--${boundary}`, `Content-Type: ${type}; charset=UTF-8`, 'Content-Transfer-Encoding: base64', '',
    b64(s.replace(/\r?\n/g, '\r\n')).replace(/.{76}/g, '$&\r\n')].join('\r\n');
  return [
    `From: "${SITE} website" <${FROM}>`,
    `To: ${TO}`,
    `Reply-To: ${f.email}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`,
    `Date: ${new Date().toUTCString().replace('GMT', '+0000')}`,
    `Message-ID: <${crypto.randomUUID()}@hitchin.ai>`,
    'MIME-Version: 1.0',
    `Content-Type: multipart/alternative; boundary="${boundary}"`,
    '',
    part('text/plain', text),
    part('text/html', html),
    `--${boundary}--`,
    '',
  ].join('\r\n');
}

async function enquiry(request, env) {
  const TO = recipient(new URL(request.url).hostname);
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
    name: oneLine(d.name, 120), phone: oneLine(d.phone, 40), email: oneLine(d.email, 160), town: oneLine(d.town, 80),
    postcode: oneLine(d.postcode, 10).toUpperCase(), property: ['Home', 'Business'].includes(d.property) ? d.property : '',
    besttime: ['Any time', 'Morning', 'Afternoon', 'Evening'].includes(d.besttime) ? d.besttime : '',
    services: (Array.isArray(d.services) ? d.services : []).map(s => SERVICES[s]).filter(Boolean),
    message: multiLine(d.message, 4000),
  };
  if (!f.name || !f.town || !f.message) return json({ error: 'Please fill in your name, town and a short message.' }, 400);
  if (f.phone.replace(/\D/g, '').length < 10) return json({ error: 'Please check your phone number.' }, 400);
  if (!/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(f.email)) return json({ error: 'Please check your email address.' }, 400);

  const meta = {
    origin: new URL(request.url).origin,
    when: new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date()),
  };
  const html = enquiryHtml(f, meta);
  if (env.POSTMARK_TOKEN) {
    try {
      const { subject, text } = content(f);
      const r = await fetch('https://api.postmarkapp.com/email', {
        method: 'POST',
        headers: { accept: 'application/json', 'content-type': 'application/json', 'X-Postmark-Server-Token': env.POSTMARK_TOKEN },
        body: JSON.stringify({ From: PM_FROM, To: TO, ReplyTo: `${f.name.replace(/[",<>]/g, '')} <${f.email}>`, Subject: subject,
          TextBody: text, HtmlBody: html, MessageStream: 'outbound', Tag: 'enquiry', TrackOpens: false, TrackLinks: 'None' }),
      });
      if (r.ok) return json({ ok: true });
      console.log('postmark failed:', r.status, (await r.text()).slice(0, 300));
    } catch (err) {
      console.log('postmark error:', err && err.message);
    }
  }
  if (!env.ENQUIRY) return json({ error: FALLBACK }, 503);
  try {
    await env.ENQUIRY.send(new EmailMessage(FROM, TO, mime(f, TO, html)));
  } catch (err) {
    console.log('send failed:', err && err.message);
    return json({ error: FALLBACK }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const LIVE = 'j-clean.co.uk';
    // One canonical address: https://j-clean.co.uk (www, the preview address and http all 301 there)
    if (!url.pathname.startsWith('/api/') && (url.hostname !== LIVE || url.protocol === 'http:')) {
      // Old .php/image URLs on www or http go straight to their new page in one hop
      const legacy = legacyRedirect(new URL(url.pathname + url.search, `https://${LIVE}`));
      return legacy || Response.redirect(`https://${LIVE}${url.pathname}${url.search}`, 301);
    }
    if (url.pathname === '/api/enquiry') {
      if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
      return enquiry(request, env);
    }
    const legacy = legacyRedirect(url);
    if (legacy) return legacy;
    // Permanent (301) redirect to the trailing-slash version of page addresses (assets would otherwise use a 307)
    if (!url.pathname.endsWith('/') && !/\.[a-z0-9]+$/i.test(url.pathname)) {
      const probe = await env.ASSETS.fetch(new Request(new URL(url.pathname + '/', url.origin), { method: 'HEAD' }));
      if (probe.status === 200) return Response.redirect(`https://${LIVE}${url.pathname}/${url.search}`, 301);
    }
    return env.ASSETS.fetch(request);
  },
};
