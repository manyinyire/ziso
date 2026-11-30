<p align="center"><img src="assets/ziso.svg" width="96" alt="Ziso eye mark" /></p>

# Ziso

![Version](https://img.shields.io/badge/v7.3.1-ziso-brightgreen)

**Ziso means eye.** An agent platform for authorized security testing, with a
Python backend, an operator console, tool plugins, and engagement evidence.

Ziso supports individual agents and coordinated teams, multiple model providers,
local or containerized execution, and saved engagement state. It is under active
development; validate workflows against a local lab before relying on results.

## Install from this repository

Requires Python 3.10+ on Linux or macOS. The web console build also requires
Node.js 24 and pnpm 10.29.3. External security tools and model-provider credentials
are configured separately.

```bash
git clone https://github.com/manyinyire/Ma1.git
cd Ma1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ziso version
ziso doctor
```

The repository is named `Ma1`; the application, Python package, and command are
`ziso`. Install this checkout; a public package-registry release is not assumed.

The native installer is also available:

```bash
bash install.sh --help
```

## Build the web console

```bash
cd server/web/console-ui
pnpm install --frozen-lockfile --ignore-scripts
pnpm test
pnpm run build
cd ../../..
```

The build writes to `ziso/ui/dist`, where the Python web server reads it. Release
wheels include these assets when built after the console. A source-only install
without the console build uses the embedded fallback interface.

The browser uses the vendored engine's shared TypeScript contracts directly.
It does not require the engine's server build or upstream generation scripts.

## Use

```bash
ziso                  # interactive console
ziso settings         # configure providers and runtime options
ziso operator         # observe and steer agents
ziso lab up           # start the bundled local training environment
ziso tools            # available tools and dependencies
ziso web              # web console
```

Runtime data lives under `~/.ziso`; environment overrides use the `ZISO_` prefix.
Existing installations under another product name are not automatically moved.
Keep previous data backed up and select any migration explicitly.

## Development

```bash
python -m pytest ziso/tests/ -m "not ai" --timeout=300
python -m ruff check ziso/
# Backend tests, lint, frontend tests/build, and Python distribution:
bash scripts/verify-ci.sh
```

The tests isolate their configuration and workspace from operator data. Tests
marked `ai` require live model access and are excluded from normal CI. The full
installer migration test additionally requires `ZISO_TEST_INSTALLER=1` on a
disposable machine because it can install system packages. The UI
unit suite runs without a browser or model credentials.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the source layout and
[CONTRIBUTING.md](CONTRIBUTING.md) for contributor setup.

## Legal disclaimer

Use only against systems you own or have explicit authorization to test.
Review generated findings and their evidence before reporting them.

Licensed under AGPL-3.0-or-later. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for
upstream attribution. Third-party components retain their own license notices.
