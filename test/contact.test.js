import test from 'node:test';
import assert from 'node:assert/strict';
import handler from '../api/contact.js';

const good = { naam: 'Test', email: 'test@voorbeeld.nl', bericht: 'Hallo', onderwerp: 'Vraag' };
async function call(body, { method = 'POST', origin = 'https://site.nl' } = {}) {
  const res = { setHeader() {}, status(code) { this.code = code; return this; }, json(data) { this.data = data; return this; } };
  await handler({ method, body, headers: { origin, host: 'site.nl' } }, res);
  return res;
}
for (const key of ['SMTP_HOST', 'SMTP_USER', 'SMTP_PASS']) delete process.env[key];

test('alleen POST', async () => assert.equal((await call(good, { method: 'GET' })).code, 405));
test('andere website geweigerd', async () => assert.equal((await call(good, { origin: 'https://ander.nl' })).code, 403));
test('ongeldig e-mailadres geweigerd', async () => assert.equal((await call({ ...good, email: 'a@b.nl,c@d.nl' })).code, 400));
test('leeg bericht geweigerd', async () => assert.equal((await call({ ...good, bericht: ' ' })).code, 400));
test('spamrobot krijgt stil akkoord', async () => assert.equal((await call({ ...good, website: 'x' })).code, 200));
test('zonder mailbox geen vals succes', async () => assert.equal((await call(good)).code, 503));
