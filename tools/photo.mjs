// Chiffre la photo de fond et affiche le code du lien à envoyer.
//   node tools/photo.mjs <photo.jpg> [code existant]
// Sans code, un nouveau est tiré au hasard : les anciens liens ne marchent alors plus.
// La photo en clair et le code ne doivent jamais être commités : ce dépôt est public.
import { readFileSync, writeFileSync } from 'node:fs';
import { randomBytes, webcrypto } from 'node:crypto';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const [src, given] = process.argv.slice(2);
if (!src) { console.error('usage : node tools/photo.mjs <photo.jpg> [code]'); process.exit(1); }
const code = given || randomBytes(16).toString('base64url');
const raw = Buffer.from(code, 'base64url');
if (raw.length !== 16) { console.error('Ce code n\'a pas la bonne longueur.'); process.exit(1); }
const key = await webcrypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt']);
const iv = randomBytes(12);
const enc = await webcrypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, readFileSync(src));
writeFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', 'photo.enc'), Buffer.concat([iv, Buffer.from(enc)]));
console.log(code);
