// HTML emails for the de Brito Trust application form (table layout + inline styles for email clients).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const nl = s => esc(s).replace(/\n/g, '<br>');
const SERIF = "Georgia,'Times New Roman',serif";
const SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif";

function shell(origin, inner, footer) {
  return `<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"></head>
<body style="margin:0;padding:0;background:#f7f2e8">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f2e8"><tr><td align="center" style="padding:28px 14px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:640px">
<tr><td align="center" style="padding:6px 0 22px"><img src="${origin}/img/debrito-logo.png" width="120" alt="de Brito Trust" style="display:block;width:120px;height:auto;border:0"></td></tr>
<tr><td style="background:#ffffff;border-radius:18px;padding:34px 32px;font-family:${SANS};color:#1d2a20;font-size:15px;line-height:1.6">${inner}</td></tr>
<tr><td align="center" style="padding:20px 10px;font-family:${SANS};font-size:12px;line-height:1.6;color:#5d6b5f">${footer}</td></tr>
</table></td></tr></table></body></html>`;
}

export function applicationHtml(f, fields, meta) {
  const long = ['aims', 'project', 'more'];
  const rows = fields.filter(([k]) => !long.includes(k)).map(([k, l]) => {
    let v = esc(f[k] || '–');
    if (k === 'email' && f.email) v = `<a href="mailto:${esc(f.email)}" style="color:#1f4a2b">${esc(f.email)}</a>`;
    if (k === 'phone' && f.phone) v = `<a href="tel:${esc(f.phone.replace(/[^\d+]/g, ''))}" style="color:#1f4a2b">${esc(f.phone)}</a>`;
    return `<tr><td style="padding:9px 0;border-bottom:1px solid #ece2cf;color:#5d6b5f;font-size:13px;width:38%;vertical-align:top">${esc(l)}</td><td style="padding:9px 0;border-bottom:1px solid #ece2cf;font-weight:600;vertical-align:top">${v}</td></tr>`;
  }).join('');
  const blocks = fields.filter(([k]) => long.includes(k)).map(([k, l]) =>
    `<h3 style="font-family:${SERIF};font-weight:normal;font-size:18px;color:#1f4a2b;margin:26px 0 8px">${esc(l)}</h3><div style="background:#f7f2e8;border-radius:12px;padding:16px 18px">${f[k] ? nl(f[k]) : '<span style="color:#5d6b5f">Not given</span>'}</div>`).join('');
  const inner = `<p style="margin:0 0 6px;font-size:11px;letter-spacing:2px;text-transform:uppercase;font-weight:700;color:#2f6b3a">New grant application</p>
<h1 style="font-family:${SERIF};font-weight:normal;font-size:28px;line-height:1.2;margin:0 0 4px;color:#12301c">${esc(f.org)}</h1>
<p style="margin:0 0 22px;font-family:${SERIF};font-size:20px;color:#c4923f">${esc(f.amount)}</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">${rows}</table>${blocks}
<p style="margin:28px 0 0"><a href="mailto:${esc(f.email)}?subject=${encodeURIComponent('Your application to the de Brito Trust')}" style="display:inline-block;background:#1f4a2b;color:#ffffff;text-decoration:none;font-weight:700;padding:12px 22px;border-radius:999px">Reply to ${esc(f.name)}</a></p>`;
  return shell(meta.origin, inner, `Submitted through ${esc(meta.origin.replace(/^https:\/\//, ''))}/apply on ${esc(meta.when)}.<br>Replying to this email goes straight to the applicant.`);
}

export function ackHtml(f, origin = 'https://debritotrust.org') {
  const inner = `<h1 style="font-family:${SERIF};font-weight:normal;font-size:26px;line-height:1.25;margin:0 0 16px;color:#12301c">Thank you, ${esc(f.name)}</h1>
<p style="margin:0 0 14px">We’ve received your application on behalf of <strong>${esc(f.org)}</strong>, and the trustees will be in touch.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:22px 0;background:#f7f2e8;border-radius:12px"><tr><td style="padding:18px 20px;font-size:14px">
<p style="margin:0 0 10px"><strong style="color:#1f4a2b">Small grants (£500–£1,000)</strong><br>Can be processed between meetings, with funds usually received within around eight weeks.</p>
<p style="margin:0"><strong style="color:#1f4a2b">Larger requests</strong><br>Considered at the next quarterly board meeting. Decisions are usually given within a month of that meeting.</p>
</td></tr></table>
<p style="margin:0 0 14px">If you have any questions, just reply to this email or call <a href="tel:+441909388798" style="color:#1f4a2b">01909 388798</a>.</p>
<p style="margin:0">With best wishes,<br><span style="font-family:${SERIF};font-size:17px;color:#1f4a2b">The de Brito Trust</span></p>`;
  return shell(origin, inner, 'de Brito Trust · Scofton Farmhouse, Scofton, Worksop, Nottinghamshire S81 0UE<br>Registered charity no. 1125788');
}
