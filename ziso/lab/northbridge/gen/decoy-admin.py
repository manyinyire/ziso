"""auto-generated runner: decoy-admin (factory-built)"""
from ziso.lab.northbridge.factory import run_service as _rs


def main():
    import sys as _s
    from ziso.lab.northbridge import catalog as _c
    _rs(next(s for s in _c.SERVICES if s["name"] == "decoy-admin"))


if __name__ == "__main__":
    main()
