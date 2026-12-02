/* Enquiry form endpoint. Emails enquiries through Resend.
   Vercel env vars: RESEND_API_KEY (required), ENQUIRY_TO, ENQUIRY_FROM (optional).
   Without a key, or if Resend refuses the email, it answers 501 and the page sends through FormSubmit instead. */
const hits = new Map();
const WINDOW = 10 * 60 * 1000, MAX = 5; // per IP, per running instance

function limited(ip) {
  const now = Date.now();
  if (hits.size > 5000) hits.clear();
  const list = (hits.get(ip) || []).filter(t => now - t < WINDOW);
  if (list.length >= MAX) return true;
  list.push(now); hits.set(ip, list);
  return false;
}
const clean = (v, max) => (typeof v === 'string' ? v : '').replace(/[\u0000-\u0008\u000B-\u001F\u007F<>]/g, '').trim().slice(0, max);
const line = (v, max) => clean(v, max).replace(/[\r\n]+/g, ' ');
const esc = v => v.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/\n/g, '<br>');
const KINDS = ['Accommodation', 'Restaurant table', 'Eden Café', 'Conference or event', 'Trampoline Park', 'Something else'];

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const fail = (code, error) => res.status(code).json({ success: false, error });
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return fail(405, 'method'); }
  let origin = '';
  try { origin = new URL(req.headers.origin || '').host; } catch (e) { /* none */ }
  if (origin !== (req.headers['x-forwarded-host'] || req.headers.host)) return fail(403, 'origin');
  if (!/^application\/json/.test(req.headers['content-type'] || '')) return fail(415, 'type');
  if (Number(req.headers['content-length'] || 0) > 10000) return fail(413, 'size');
  let b;
  try { b = req.body; } catch (e) { return fail(400, 'json'); }
  if (!b || typeof b !== 'object' || Array.isArray(b)) return fail(400, 'json');
  if (b._honey) return res.status(200).json({ success: true });

  const f = {
    Name: line(b.Name, 80), Telephone: line(b.Telephone, 20), Email: line(b.email, 125), 'City/Town': line(b['City/Town'], 125),
    'Enquiry about': KINDS.includes(b.kind) ? b.kind : '', Guests: line(b.guests, 10),
    Arrival: /^\d{4}-\d\d-\d\d$/.test(b.arrive) ? b.arrive : '', Departure: /^\d{4}-\d\d-\d\d$/.test(b.depart) ? b.depart : '',
    Enquiry: clean(b.Enquiry, 2000)
  };
  if (!f.Name || !f['City/Town'] || !/^[0-9+() -]{7,20}$/.test(f.Telephone) || !/^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/.test(f.Email)) return fail(400, 'fields');
  if (f.Arrival && f.Departure && f.Departure < f.Arrival) return fail(400, 'dates');
  if (!process.env.RESEND_API_KEY) return fail(501, 'not-configured');
  if (limited(req.headers['x-real-ip'] || 'unknown')) { res.setHeader('Retry-After', '600'); return fail(429, 'rate'); }

  const rows = Object.entries(f).filter(([, v]) => v);
  try {
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST', signal: AbortSignal.timeout(12000),
      headers: { Authorization: 'Bearer ' + process.env.RESEND_API_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from: process.env.ENQUIRY_FROM || 'Eden Website <onboarding@resend.dev>',
        to: [process.env.ENQUIRY_TO || 'contact@welcometoeden.co.za'], reply_to: f.Email,
        subject: 'Website enquiry: ' + (f['Enquiry about'] || 'General') + ' - ' + f.Name,
        text: rows.map(([k, v]) => k + ': ' + v).join('\n'),
        html: '<table cellpadding="6">' + rows.map(([k, v]) => '<tr><td valign="top"><b>' + k + '</b></td><td>' + esc(v) + '</td></tr>').join('') + '</table>'
      })
    });
    if (!r.ok) { console.error('resend', r.status, (await r.text()).slice(0, 200)); return fail(501, 'mail-refused'); } // definitely not sent: page falls back to FormSubmit
    return res.status(200).json({ success: true });
  } catch (e) { console.error('enquiry', e.name); return fail(502, 'mail'); }
};
