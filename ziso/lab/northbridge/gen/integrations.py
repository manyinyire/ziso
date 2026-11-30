"""auto-generated runner: integrations (factory-built)"""
from ziso.lab.northbridge.factory import run_service as _rs


def main():
    import sys as _s
    from ziso.lab.northbridge import catalog as _c
    _rs(next(s for s in _c.SERVICES if s["name"] == "integrations"))


if __name__ == "__main__":
    main()
