import { fileURLToPath } from "node:url";

// Only the browser-safe shared contracts are needed here. The vendored engine
// is source-only; its full server build requires upstream-only generators.
const shared = fileURLToPath(new URL("./vendor/engine/src/shared", import.meta.url));

export const engineAliases = [
  { find: /^@0\/engine\/dist\/shared\/(.*)\.js$/, replacement: `${shared}/$1.ts` },
  { find: /^@0\/engine\/shared\/(.*)$/, replacement: `${shared}/$1` },
  { find: "@0/engine/shared", replacement: `${shared}/index.ts` },
];
