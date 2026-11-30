"""Split shim — the real package lives at ziso.server.platform (the client/server split, phase B)."""

import sys as _sys

import ziso.server.platform as _real

_sys.modules[__name__] = _real
