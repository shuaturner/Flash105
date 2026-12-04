import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { getFromPrepared, preprocessPlayer } from './dist/src/ejs/yt/solver/solvers.js';

// Prototype initialization must survive preprocessing; unrelated calls must not.
const source = `(function () {
  var g = {};
  g.inherit = function (child, parent) {
    child.prototype = Object.create(parent.prototype);
  };
  function Base() {}
  Base.prototype.addOnDisposeCallback = function () {};
  function Child() { this.addOnDisposeCallback(); }
  g.inherit(Child, Base), unrelatedBrowserCall();
  var instance = new Child();
}).call(this);`;
assert.doesNotThrow(() => getFromPrepared(preprocessPlayer(source)));
console.log('Prototype initialization regression passed.');

// Optional integration fixture downloaded from YouTube, not shipped in the image.
if (process.argv[2]) {
  const solvers = getFromPrepared(preprocessPlayer(await readFile(process.argv[2], 'utf8')));
  assert.equal(solvers.n('rYKKd90cGmViBQaX'), '3tU2ya-IJqhNt');
  console.log('YouTube player 92eef845 n-challenge regression passed.');
}
