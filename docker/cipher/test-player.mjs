import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { PlayerScript } from './dist/src/player.js';
import { getFromPrepared, preprocessPlayer } from './dist/src/ejs/yt/solver/solvers.js';

const variants = [
  'player_ias_tcl.vflset/en_GB/base.js',
  'player_es6_tcl.vflset/en_GB/base.js',
  'player_embed_tcl.vflset/en_GB/base.js',
  'player_embed_es6_tcl.vflset/en_GB/base.js',
  'player-plasma-ias-phone-tcl-en_GB.vflset/base.js',
  'player-plasma-es6-tcl-en_GB.vflset/base.js',
  'tv-player-ias-tcl.vflset/tv-player-ias-tcl.js',
  'tv-player-es6-tcl.vflset/tv-player-es6-tcl.js',
  'player_ias.vflset/en_US/base.js',
  'player_embed.vflset/en_GB/base.js',
  'tv-player-ias.vflset/tv-player-ias.js',
];
for (const variant of variants) {
  const path = `/s/player/b6fad11a/${variant}`;
  assert.equal(PlayerScript.fromUrl(path).toUrl(), `https://www.youtube.com${path}`);
  assert.equal(PlayerScript.fromUrl(`https://www.youtube.com${path}`).toUrl(), `https://www.youtube.com${path}`);
}
assert.throws(() => PlayerScript.fromUrl('/s/player/b6fad11a/unknown/base.js'));
console.log('Player URL round-trip regressions passed (including exact en_GB TCL failure).');

if (process.argv[2]) {
  // Upstream EJS fixture for player 92eef845, embed TCL variant.
  const solvers = getFromPrepared(preprocessPlayer(await readFile(process.argv[2], 'utf8')));
  assert.equal(solvers.n('rYKKd90cGmViBQaX'), 'Tk5OqnIAYVzPJeT');
  const input = String.fromCharCode(...Array.from({ length: 107 }, (_, i) => i));
  const expected = '696867666564636261605F5E5D5C5B5A5958576A5554535251504F4E4D4C4B4A494847464544433C41403F3E3D563B3A393837363534333231302F2E2D2C2B2A292827262524232221201F1E1D1C1B1A191817161514131211100F0E0D0C0B0A09080706050403';
  assert.equal(Buffer.from(solvers.sig(input), 'latin1').toString('hex').toUpperCase(), expected);
  console.log('Real TCL player n/signature challenge regressions passed.');
}
if (process.argv[3]) {
  const raw = await readFile(process.argv[3], 'utf8');
  const solvers = getFromPrepared(preprocessPlayer(raw));
  assert.ok(solvers.n('rYKKd90cGmViBQaX'));
  assert.ok(solvers.sig('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'));
  console.log('Current b6fad11a en_GB embed TCL player generates both challenge solutions.');
}
