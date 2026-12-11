/*
 * Branded HTML enquiry email. Email-safe: table layout, inline styles, no web fonts or SVG
 * (Outlook and Gmail ignore them), PNG logo, bulletproof buttons. Every form value is escaped.
 * Brand settings come in as `brand`, so sister brands only change colours, logo and name.
 */
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SERIF = "Georgia, 'Times New Roman', serif";
const SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif";

function siteHref(v) {
  const s = String(v || '').trim();
  if (/^https?:\/\/[\w.-]+\.[a-z]{2,}(?:[/?#]\S*)?$/i.test(s)) return s;
  if (/^[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?:[/?#]\S*)?$/i.test(s)) return 'https://' + s;
  return ''; // anything else is shown as plain text, never linked
}

function button(href, label, bg, fg) {
  return `<td class="btn-cell" style="padding:0 10px 10px 0"><table role="presentation" class="btn-table" cellpadding="0" cellspacing="0" border="0"><tr>
    <td bgcolor="${bg}" style="border-radius:8px;background:${bg}">
      <a href="${esc(href)}" class="btn-link" style="display:inline-block;padding:14px 22px;font:600 15px/1 ${SANS};color:${fg};text-decoration:none;border-radius:8px;white-space:nowrap">${esc(label)}</a>
    </td></tr></table></td>`;
}

function row(label, valueHtml, b, last) {
  return `<tr>
    <td valign="top" style="padding:14px 16px 14px 0;width:120px;font:600 13px/1.4 ${SANS};color:${b.muted};${last ? '' : `border-bottom:1px solid ${b.line};`}">${esc(label)}</td>
    <td valign="top" style="padding:14px 0;font:400 16px/1.45 ${SANS};color:${b.ink};${last ? '' : `border-bottom:1px solid ${b.line};`}">${valueHtml}</td>
  </tr>`;
}

export function enquiryHtml(f, meta, b) {
  const first = f.name.split(/\s+/)[0] || f.name;
  const services = f.services
    ? f.services.split(/\s*,\s*/).filter(Boolean).map((s) =>
        `<span style="display:inline-block;margin:0 6px 6px 0;padding:6px 10px;border-radius:6px;background:${b.tint};color:${b.ink};font:600 13px/1.2 ${SANS}">${esc(s)}</span>`).join('')
    : `<span style="color:${b.muted}">Not specified</span>`;
  const link = (href, text) => `<a href="${esc(href)}" style="color:${b.deep};text-decoration:underline">${esc(text)}</a>`;
  const site = siteHref(f.site);
  const rows = [
    ['Name', esc(f.name)],
    ['Company', f.company ? esc(f.company) : `<span style="color:${b.muted}">Not given</span>`],
    ['Email', link('mailto:' + f.email, f.email)],
    ['Phone', f.phone ? link('tel:' + f.phone.replace(/[^\d+]/g, ''), f.phone) : `<span style="color:${b.muted}">Not given</span>`],
    ['Interested in', services],
    ['Current website', site ? link(site, f.site) : (f.site ? esc(f.site) : `<span style="color:${b.muted}">Not given</span>`)],
  ];
  const message = esc(f.message).replace(/\n/g, '<br>');
  const replyHref = `mailto:${f.email}?subject=${encodeURIComponent('Re: your enquiry to ' + b.name)}`;
  const preheader = `${f.name}${f.company ? ' from ' + f.company : ''}: ${f.message.slice(0, 120)}`;

  return `<!DOCTYPE html>
<html lang="en-GB"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>${esc(meta.subject)}</title>
<style>
  @media (max-width:620px){ .card{border-radius:0!important} .pad{padding-left:22px!important;padding-right:22px!important} .h1{font-size:30px!important} .lbl{display:block!important;width:auto!important;padding-bottom:2px!important;border-bottom:0!important} .val{display:block!important;padding-top:0!important} .btn-cell{display:block!important;padding-right:0!important} .btn-table{width:100%!important} .btn-link{display:block!important;text-align:center!important} }
</style>
</head>
<body style="margin:0;padding:0;background:${b.cream}">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:${b.cream}">${esc(preheader)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="${b.cream}" style="background:${b.cream}">
<tr><td align="center" style="padding:28px 12px">
  <table role="presentation" class="card" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden">
    <tr><td class="pad" style="padding:26px 36px 22px;background:#ffffff">
      <img src="${esc(meta.logo)}" width="190" alt="${esc(b.name)}" style="display:block;width:190px;max-width:60%;height:auto;border:0">
    </td></tr>
    <tr><td class="pad" bgcolor="${b.brand}" style="padding:30px 36px 32px;background:${b.brand}">
      <p style="margin:0 0 8px;font:600 14px/1.3 ${SANS};color:${b.onBrand}">New website enquiry</p>
      <h1 class="h1" style="margin:0;font:700 36px/1.1 ${SERIF};color:${b.onBrand}">${esc(f.name)}${f.company ? `<br><span style="font-weight:400;font-size:24px">${esc(f.company)}</span>` : ''}</h1>
    </td></tr>
    <tr><td class="pad" style="padding:30px 36px 8px">
      <p style="margin:0 0 10px;font:600 13px/1.4 ${SANS};color:${b.muted}">About their project</p>
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
        <td style="border-left:4px solid ${b.brand};background:${b.cream};padding:18px 20px;border-radius:0 10px 10px 0;font:400 17px/1.6 ${SANS};color:${b.ink}">${message}</td>
      </tr></table>
    </td></tr>
    <tr><td class="pad" style="padding:22px 36px 6px">
      <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
        ${button(replyHref, 'Reply to ' + first, b.inkDeep, b.cream)}
        ${f.phone ? button('tel:' + f.phone.replace(/[^\d+]/g, ''), 'Call ' + f.phone, b.brand, b.onBrand) : ''}
      </tr></table>
    </td></tr>
    <tr><td class="pad" style="padding:14px 36px 10px">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
        ${rows.map(([l, v], i) => row(l, v, b, i === rows.length - 1)).join('').replace(/<td valign="top" style="padding:14px 16px/g, '<td class="lbl" valign="top" style="padding:14px 16px').replace(/<td valign="top" style="padding:14px 0;/g, '<td class="val" valign="top" style="padding:14px 0;')}
      </table>
    </td></tr>
    <tr><td class="pad" style="padding:18px 36px 28px;border-top:1px solid ${b.line}">
      <p style="margin:0;font:400 13px/1.55 ${SANS};color:${b.muted}">Sent from ${esc(meta.host + (meta.page || ''))} on ${esc(meta.when)}.<br>Hitting reply goes straight to ${esc(first)} at ${esc(f.email)}.</p>
    </td></tr>
  </table>
</td></tr>
</table>
</body></html>`;
}
