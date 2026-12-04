# Cipher compatibility fix

`solvers.ts` is the pinned Sagexdd cipher solver with the prototype-helper fix
backported from yt-dlp/ejs commit `40b7a7d4aee59853043ab204b6ee0d96ec92c646`
(Unlicense). The existing sequence-expression unpacking remains in place.

Without this change, preprocessing removes inheritance setup calls needed by
recent YouTube players, causing `a.addOnDisposeCallback is not a function`.
Only calls to detected prototype helpers are retained; unrelated browser
initialization calls remain excluded.

The Docker build overlays this file and runs `test-solvers.mjs` after compiling.
To additionally verify the upstream real-player regression from a cipher source
directory, download player `92eef845` (`player_ias.vflset/en_US/base.js`) from
YouTube and run `node test-solvers.mjs /path/to/player.js` after building.
The expected n-challenge result comes from the upstream regression fixture.
