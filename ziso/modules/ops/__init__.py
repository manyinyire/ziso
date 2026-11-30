"""Split shim — the real package lives at ziso.server.ops (the client/server split, phase B)."""

import sys as _sys

import ziso.server.ops as _real

_sys.modules[__name__] = _real
