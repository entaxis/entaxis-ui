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
# The host is built with web:build's own flags (no path of the machine that
# builds reaches a page, HOST-1), and its three files must have the SHA-256
# writers/run-host/run-host.sha256 records, entaxis-host's two builds of the
# pin. The interpreter is built only when the page module of the
# entaxis-host-web cir-run-web links is the pinned one byte for byte: the
# module refuses an interpreter of another host (`host-mismatch`, HOST-2), so
# until cir's pin links this host the build writes no interpreter and
# run-host.json says why. Needs cargo with the target wasm32-unknown-unknown,
# wasm-bindgen 0.2.130 and node; run through the build pool: `task run-host`.
set -euo pipefail

bindgen=0.2.130
if [ "$(wasm-bindgen --version 2>/dev/null)" != "wasm-bindgen $bindgen" ]; then
  echo "run-host: wasm-bindgen $bindgen is needed, the version of the pinned crates' wasm-bindgen; found: $(wasm-bindgen --version 2>&1 || true)" >&2
  exit 1
fi

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
out=$root/build/run-host
work=$root/build/run-host-work
rm -rf "$out"
mkdir -p "$out" "$work"
cargo_home=${CARGO_HOME:-$HOME/.cargo}

cargo metadata --locked --format-version 1 --manifest-path "$here/Cargo.toml" \
  --filter-platform wasm32-unknown-unknown > "$work/metadata.json"
dirs=$(node "$here/locate.mjs" dirs "$work/metadata.json")
host=$(printf '%s\n' "$dirs" | sed -n 1p)
cir=$(printf '%s\n' "$dirs" | sed -n 2p)
cir_host=$(printf '%s\n' "$dirs" | sed -n 3p)
host_root=$(cd "$host/../.." && pwd)
cir_root=$(cd "$cir/../.." && pwd)

echo "run-host: $(rustc --version), $(wasm-bindgen --version), node $(node --version)"

# The host, as entaxis-host's web:build builds it: the workspace root as
# /entaxis-host and the cargo home as /cargo, the root's mapping last, since
# the checkout lies in the cargo home and the last mapping that matches wins.
CARGO_TARGET_WASM32_UNKNOWN_UNKNOWN_RUSTFLAGS="--remap-path-prefix=$cargo_home=/cargo --remap-path-prefix=$host_root=/entaxis-host" \
  cargo build --locked --release --manifest-path "$host_root/Cargo.toml" -p entaxis-host-web \
  --lib --target wasm32-unknown-unknown --target-dir "$work/target-host"
wasm-bindgen --target web --out-dir "$work/host-pkg" \
  "$work/target-host/wasm32-unknown-unknown/release/entaxis_host_web.wasm"
cp "$work/host-pkg/entaxis_host_web.js" "$work/host-pkg/entaxis_host_web_bg.wasm" "$out/"
cp "$host/js/entaxis-host-web.js" "$out/entaxis-host-web.js"
(cd "$out" && sha256sum --quiet -c "$here/run-host.sha256") || {
  echo "run-host: the host's files are not those writers/run-host/run-host.sha256 records" >&2
  exit 1
}

if cmp -s "$host/js/entaxis-host-web.js" "$cir_host/js/entaxis-host-web.js"; then
  CARGO_TARGET_WASM32_UNKNOWN_UNKNOWN_RUSTFLAGS="--remap-path-prefix=$cargo_home=/cargo --remap-path-prefix=$cir_root=/cir" \
    cargo build --locked --release --manifest-path "$cir_root/Cargo.toml" -p cir-run-web \
    --lib --target wasm32-unknown-unknown --target-dir "$work/target-cir"
  wasm-bindgen --target web --out-dir "$work/cir-pkg" \
    "$work/target-cir/wasm32-unknown-unknown/release/cir_run_web.wasm"
  cp "$work/cir-pkg/cir_run_web.js" "$work/cir-pkg/cir_run_web_bg.wasm" "$out/"
else
  echo "run-host: no interpreter: cir-run-web links an entaxis-host-web whose page module is not the pinned one, which refuses it (host-mismatch)"
fi

for f in "$out"/*; do
  if grep -q -a -F -e /home/ -e "$cargo_home" -e "$work" "$f"; then
    echo "run-host: $(basename "$f") holds a path of the machine that built it" >&2
    exit 1
  fi
done
node "$here/locate.mjs" record "$out" "$work/metadata.json"
