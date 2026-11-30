# Ziso architecture

Ziso separates the orchestration kernel, runtime services, tool plugins, and
operator-facing clients. Python is the authoritative backend; the React console
communicates through HTTP and WebSocket interfaces.

## Source layout

- `ziso/kernel/`: contracts, module resolution and lifecycle, shared context,
  events, jobs, filesystem policy, configuration, health, and journals.
- `ziso/server/`: agent execution, model providers, tools, platform services,
  engagement operations, coordination, containers, and web APIs.
- `ziso/modules/`: tool packs, module manifests, the console entry point, and
  compatibility imports into the canonical server/client namespaces.
- `ziso/client/`: terminal UI components.
- `ziso/tests/`: backend unit, regression, architecture, and integration tests.
- `server/web/console-ui/`: React/Vite client and its Vitest tests.
- `server/web/console-ui/zero/`: adapted third-party landing-page components,
  with original licenses retained.
- `server/web/console-ui/vendor/engine/`: vendored engine source; the console
  resolves browser-safe shared contracts directly from `src/shared`.
- `ziso/ui/dist/`: generated console assets, included in release wheels.

## Kernel and imports

The kernel uses the Python standard library. It scans module manifests,
resolves dependencies, registers services, starts modules in dependency order,
and stops them in reverse order. Optional module failures can be reported
without preventing unrelated modules from starting.

`ziso/kernel/namespace_unifier.py` installs the import alias finder used by
legacy `ziso.modules.*` paths. Aliased submodules share the canonical
`ziso.server.*` module object so that singleton state is not duplicated. The
finder belongs in the kernel: importing `ziso` or its kernel must not eagerly
load any server package. The clean-interpreter regression check enforces this.

The former Rust core is retired; Python implementations remain. Some module
boundaries still rely on compatibility shims. The console API is a large
integration surface and remains a candidate for a separate refactoring effort.

## Console build and packaging

Vite and Vitest share `engine-aliases.ts`. It resolves both engine shared import
forms to the vendored TypeScript source. The vendor TypeScript configuration is
self-contained; it does not depend on absent upstream monorepo configuration.

`pnpm run build` writes the UI into the Python package at `ziso/ui/dist`. The web
server reads this path in both source checkouts and wheel installations. When
assets are absent, it serves the embedded fallback page.

Release workflows build and test the console before building the Python wheel.
No engine server generation or native parser installation is needed for this
browser bundle.

## Runtime data

The default runtime root is `~/.ziso`, separate from the source checkout.
Configuration, engagements, logs, evidence, and caches are derived through the
workspace service. `ZISO_WORKSPACE` provides an explicit self-contained override.
The rebrand uses new configuration paths and does not move another installation's
data automatically.

## Verification

CI runs backend tests on Python 3.10–3.12, coverage, lint, architecture checks,
and frontend tests/build. Type checking and dependency auditing are advisory
steps. `scripts/verify-ci.sh` provides the corresponding local test/build gates.

Historical release notes describe earlier implementations and are not the source
of truth for current paths or build commands.
