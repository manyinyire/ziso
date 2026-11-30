"""Split shim — the real package lives at ziso.server.tools (the client/server split, phase B)."""

import sys as _sys

import ziso.server.tools as _real

_sys.modules[__name__] = _real
