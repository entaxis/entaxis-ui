#!/usr/bin/env bash
# The page host of entaxis-host and cir's interpreter for the browser, built at
# the revisions writers/run-host/Cargo.toml pins (records/run-host-design.md
# §5.2), which spec-ui builds in as it builds in ui-layout's wasm module
# (records/console-design.md D165). Each is built in its own repository's
# workspace with its own Cargo.lock, as its own tasks build it (entaxis-host
# `task web:build`, cir `scripts/xcheck-run-web`), so cir-run-web keeps the
# stack its build script links. Writes build/run-host/:
#
#   entaxis-host-web.js       the page's module and its worker, entaxis-host's js/
#   entaxis_host_web.js       the host's wasm-bindgen glue, for a compiled program
#   entaxis_host_web_bg.wasm  the host, for a compiled program
#   cir_run_web.js            the interpreter's wasm-bindgen glue, for a cir/1 program
#   cir_run_web_bg.wasm       the interpreter with the host linked in
#   run-host.json             the revisions, and the size and SHA-256 of each file
#
# The page module cir-run-web's entaxis-host-web brings must be the pinned
# one byte for byte: the worker messages and the WebHost the interpreter
# links are then those the module drives (HOST-2 adds a version that the
# worker checks). Needs cargo with the target wasm32-unknown-unknown,
# wasm-bindgen 0.2.130 and node; run through the build pool: `task run-host`.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
out=$root/build/run-host
work=$root/build/run-host-work
rm -rf "$out"
mkdir -p "$out" "$work"

cargo metadata --locked --format-version 1 --manifest-path "$here/Cargo.toml" \
  --filter-platform wasm32-unknown-unknown > "$work/metadata.json"
dirs=$(node "$here/locate.mjs" dirs "$work/metadata.json")
host=$(printf '%s\n' "$dirs" | sed -n 1p)
cir=$(printf '%s\n' "$dirs" | sed -n 2p)
cir_host=$(printf '%s\n' "$dirs" | sed -n 3p)

if ! cmp -s "$host/js/entaxis-host-web.js" "$cir_host/js/entaxis-host-web.js"; then
  echo "run-host: the page module of the entaxis-host-web that cir-run-web links ($cir_host) is not the pinned one ($host)" >&2
  exit 1
fi

# No path of the machine that builds reaches a page: panic locations name
# the sources by these prefixes (HOST-1), as entaxis-host's web:build will.
cargo_home=${CARGO_HOME:-$HOME/.cargo}
export RUSTFLAGS="--remap-path-prefix=$cargo_home=/cargo --remap-path-prefix=$work=/build"

echo "run-host: $(rustc --version), $(wasm-bindgen --version), node $(node --version)"
cargo build --locked --release --manifest-path "$host/../../Cargo.toml" -p entaxis-host-web \
  --lib --target wasm32-unknown-unknown --target-dir "$work/target-host"
wasm-bindgen --target web --no-typescript --out-dir "$out" --out-name entaxis_host_web \
  "$work/target-host/wasm32-unknown-unknown/release/entaxis_host_web.wasm"
cp "$host/js/entaxis-host-web.js" "$out/entaxis-host-web.js"

cargo build --locked --release --manifest-path "$cir/../../Cargo.toml" -p cir-run-web \
  --lib --target wasm32-unknown-unknown --target-dir "$work/target-cir"
wasm-bindgen --target web --no-typescript --out-dir "$out" --out-name cir_run_web \
  "$work/target-cir/wasm32-unknown-unknown/release/cir_run_web.wasm"

for f in "$out"/*.wasm; do
  if grep -q -a -e "$HOME" -e "$work" "$f"; then
    echo "run-host: $(basename "$f") holds a path of the machine that built it" >&2
    exit 1
  fi
done
node "$here/locate.mjs" record "$out" "$work/metadata.json"
