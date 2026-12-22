import nodemailer from 'nodemailer';

const clean = (value, max) => String(value ?? '').replace(/\r/g, '').trim().slice(0, max);
const line = (value, max) => clean(value, max).replace(/\s+/g, ' ');

function sameSite(req) {
  if (!req.headers.origin) return false;
  try { return new URL(req.headers.origin).host === req.headers.host; } catch { return false; }
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ error: 'method' });
  }
  if (!sameSite(req)) return res.status(403).json({ error: 'origin' });

  let body;
  try { body = req.body; } catch { return res.status(400).json({ error: 'invalid' }); }
  if (!body || typeof body !== 'object') return res.status(400).json({ error: 'invalid' });
  // Verborgen veld: alleen spamrobots vullen dit in.
  if (body.website) return res.status(200).json({ ok: true });

  const naam = line(body.naam, 80), email = line(body.email, 120), telefoon = line(body.telefoon, 24);
  const onderwerp = line(body.onderwerp, 120) || 'Vraag aan Umentality', bericht = clean(body.bericht, 800);
  if (!naam || !bericht || !/^[^\s@<>,;:"]+@[^\s@<>,;:"]+\.[^\s@<>,;:"]+$/.test(email)) {
    return res.status(400).json({ error: 'invalid' });
  }

  const { SMTP_HOST, SMTP_PORT = '465', SMTP_USER, SMTP_PASS, MAIL_FROM = SMTP_USER, MAIL_TO = 'info@umentality.nl' } = process.env;
  if (!SMTP_HOST || !SMTP_USER || !SMTP_PASS) return res.status(503).json({ error: 'not_configured' });

  const secure = Number(SMTP_PORT) === 465;
  try {
    await nodemailer.createTransport({
      host: SMTP_HOST, port: Number(SMTP_PORT), secure, requireTLS: !secure,
      auth: { user: SMTP_USER, pass: SMTP_PASS },
      connectionTimeout: 8000, greetingTimeout: 8000, socketTimeout: 8000
    }).sendMail({
      from: { name: 'Website Umentality', address: MAIL_FROM },
      to: MAIL_TO,
      replyTo: { name: naam, address: email },
      subject: 'Website: ' + onderwerp,
      text: `Naam: ${naam}\nE-mail: ${email}\nTelefoon: ${telefoon || '-'}\nOnderwerp: ${onderwerp}\n\n${bericht}\n`
    });
    return res.status(200).json({ ok: true });
  } catch (error) {
    // Geen gegevens van de bezoeker in de logboeken.
    console.error('Versturen mislukt:', error.code || error.name);
    return res.status(502).json({ error: 'send' });
  }
}
