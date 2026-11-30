"""Split shim — the real package lives at ziso.server.providers (the client/server split, phase B)."""

import sys as _sys

import ziso.server.providers as _real

_sys.modules[__name__] = _real
