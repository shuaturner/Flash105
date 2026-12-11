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

The solver, setup, challenge extraction and utility code now track the TCL fix
from yt-dlp/ejs commit `1c493d6d0d75394de195d02e16eda724dc1bf867`
(Unlicense), with imports adapted for this Node service and sequence unpacking
retained. Meriyah is updated to the upstream-compatible 7.4.2 parser.
`player.ts` extends the pinned cipher's URL mapping to all eight TCL variants,
preserving locale and script variant rather than substituting a different player.
The normal embed mapping also now round-trips its original URL.

`test-player.mjs` runs URL round-trip regressions in every Docker build.
Optional arguments supply downloaded `92eef845` embed TCL and the reported
`b6fad11a` en_GB embed TCL player files respectively. The former is checked
against upstream's known n/signature results; the latter must generate both
challenge solutions. These downloaded scripts are test inputs only.
