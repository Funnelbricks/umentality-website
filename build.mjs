import { cpSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

// Keep the original encoded streams intact, including timestamps and audio.
const manifest = JSON.parse(readFileSync('videos.json', 'utf8'));
const parts = readdirSync('video-parts').sort();
mkdirSync('dist', { recursive: true });
cpSync('site', 'dist', { recursive: true });
for (const [file, hash] of Object.entries(manifest)) {
  const chunks = parts.filter(name => name.startsWith(file + '.'));
  const media = Buffer.concat(chunks.map(name => readFileSync('video-parts/' + name)));
  if (createHash('sha256').update(media).digest('hex') !== hash) {
    throw new Error('Controle mislukt voor ' + file + '. Controleer de bestanden in video-parts.');
  }
  writeFileSync('dist/' + file, media);
  console.log(file, media.length, 'bytes');
}
