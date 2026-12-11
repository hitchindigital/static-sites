/*
 * Enquiry notification email (HTML), built for email clients: tables, inline styles, no web fonts, PNG logo.
 * f = cleaned form fields, meta = { origin, when }
 */
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const C = { brand: '#7a71b4', deep: '#4d4580', night: '#241f42', ink: '#231f20', text: '#3b3647', muted: '#6c667a', tint: '#f4f2fb', line: '#e7e3f0' };
const SANS = "font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;";
const SERIF = "font-family:Georgia,'Times New Roman',serif;";

function button(href, label, primary) {
  const bg = primary ? C.deep : '#ffffff';
  const fg = primary ? '#ffffff' : C.deep;
  const border = primary ? C.deep : C.line;
  return `<td style="padding:0 10px 10px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="${bg}" style="border-radius:999px;border:2px solid ${border};">
<a href="${esc(href)}" style="display:inline-block;white-space:nowrap;padding:12px 20px;${SANS}font-size:15px;font-weight:700;line-height:1;color:${fg};text-decoration:none;border-radius:999px;">${label}</a>
</td></tr></table></td>`;
}

function row(label, valueHtml) {
  return `<tr>
<td valign="top" style="padding:11px 0;border-bottom:1px solid ${C.line};${SANS}font-size:13px;line-height:20px;color:${C.muted};width:120px;">${label}</td>
<td valign="top" style="padding:11px 0;border-bottom:1px solid ${C.line};${SANS}font-size:15px;line-height:20px;color:${C.ink};font-weight:600;">${valueHtml}</td>
</tr>`;
}

export function enquiryHtml(f, meta) {
  const telDigits = f.phone.replace(/[^\d+]/g, '');
  const tel = telDigits.startsWith('0') ? '+44' + telDigits.slice(1) : telDigits;
  const first = esc(f.name.split(/\s+/)[0] || f.name);
  const replySubject = encodeURIComponent('Your J-Clean enquiry');
  const where = [f.town, f.postcode].filter(Boolean).map(esc).join(', ');
  const chips = f.services.length
    ? f.services.map(s => `<span style="display:inline-block;margin:0 6px 6px 0;padding:5px 12px;border-radius:999px;background:${C.tint};color:${C.deep};font-size:13px;font-weight:700;">${esc(s)}</span>`).join('')
    : `<span style="color:${C.muted};font-weight:500;">Not specified</span>`;
  const message = esc(f.message).replace(/\n/g, '<br>');
  const preheader = `${f.name}${f.town ? ' in ' + f.town : ''}${f.services.length ? ' – ' + f.services.join(', ') : ''}`;

  return `<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>New J-Clean enquiry</title></head>
<body style="margin:0;padding:0;background:${C.tint};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:${C.tint};">${esc(preheader)}&#8199;&#65279;&#847;&#8199;&#65279;&#847;&#8199;&#65279;&#847;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="${C.tint}" style="background:${C.tint};">
<tr><td align="center" style="padding:28px 14px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;">

<tr><td style="padding:0 6px 18px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td><a href="${esc(meta.origin)}/"><img src="${esc(meta.origin)}/img/email-logo.png" width="150" height="48" alt="J-Clean" style="display:block;border:0;width:150px;height:auto;"></a></td>
<td align="right" style="${SANS}font-size:12px;color:${C.muted};">${esc(meta.when)}</td>
</tr></table></td></tr>

<tr><td bgcolor="#ffffff" style="background:#ffffff;border-radius:18px;border:1px solid ${C.line};overflow:hidden;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr><td height="6" bgcolor="${C.brand}" style="background:${C.brand};font-size:0;line-height:0;border-radius:18px 18px 0 0;">&nbsp;</td></tr>
<tr><td style="padding:30px 32px 8px;">
<div style="${SANS}font-size:12px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:${C.brand};">New website enquiry</div>
<h1 style="margin:10px 0 6px;${SERIF}font-size:28px;line-height:34px;font-weight:600;color:${C.ink};">${esc(f.name)}</h1>
<div style="${SANS}font-size:15px;line-height:22px;color:${C.muted};">${where || '&nbsp;'}${f.property ? ` &middot; ${esc(f.property)}` : ''}</div>
</td></tr>

<tr><td style="padding:18px 32px 8px;">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
${button(`tel:${tel}`, `Call ${first}`, true)}
${button(`mailto:${f.email}?subject=${replySubject}`, 'Reply by email', false)}
</tr></table></td></tr>

<tr><td style="padding:8px 32px 6px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
${row('Phone', `<a href="tel:${esc(tel)}" style="color:${C.deep};text-decoration:none;">${esc(f.phone)}</a>`)}
${row('Email', `<a href="mailto:${esc(f.email)}" style="color:${C.deep};text-decoration:none;word-break:break-all;">${esc(f.email)}</a>`)}
${row('Location', where || '–')}
${row('Home / business', esc(f.property || '–'))}
${row('Best time to call', esc(f.besttime || 'Any time'))}
<tr><td valign="top" style="padding:13px 0 7px;${SANS}font-size:13px;line-height:20px;color:${C.muted};width:120px;">Services</td>
<td valign="top" style="padding:11px 0 5px;${SANS}">${chips}</td></tr>
</table></td></tr>

<tr><td style="padding:14px 32px 32px;">
<div style="${SANS}font-size:13px;color:${C.muted};margin-bottom:8px;">Their message</div>
<div style="background:${C.tint};border-left:4px solid ${C.brand};border-radius:0 12px 12px 0;padding:18px 20px;${SANS}font-size:15px;line-height:24px;color:${C.text};">${message}</div>
</td></tr>
</table></td></tr>

<tr><td align="center" style="padding:20px 12px 0;${SANS}font-size:12px;line-height:18px;color:${C.muted};">
Sent from the enquiry form on <a href="${esc(meta.origin)}/" style="color:${C.deep};">${esc(meta.origin.replace(/^https?:\/\//, ''))}</a>.<br>
Hit reply to answer ${first} directly.
</td></tr>

</table></td></tr></table>
</body></html>`;
}
