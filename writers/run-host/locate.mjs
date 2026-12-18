// The helper of build.sh (records/run-host-design.md §5.2), no dependencies.
//
//   node locate.mjs dirs <metadata.json>
//     prints three lines: the crate directory of entaxis-host-web at the
//     revision writers/run-host/Cargo.toml pins, that of cir-run-web, and that
//     of the entaxis-host-web cir-run-web links; each from `cargo metadata`.
//   node locate.mjs record <out dir> <metadata.json>
//     writes <out dir>/run-host.json: the revision of each source and the
//     size and SHA-256 of each file build.sh wrote, which spec-ui builds in.
import {createHash} from "node:crypto"
import {readFileSync, readdirSync, writeFileSync} from "node:fs"
import path from "node:path"

const [mode, ...args] = process.argv.slice(2)

function packages(file) {
  const metadata = JSON.parse(readFileSync(file, "utf8"))
  const byId = new Map(metadata.packages.map(p => [p.id, p]))
  const root = metadata.packages.find(p => p.name === "run-host-pins")
  if (!root) throw new Error(`${file}: no package run-host-pins`)
  const dep = (owner, name) => {
    const node = metadata.resolve.nodes.find(n => n.id === owner.id)
    const id = node?.deps.find(d => byId.get(d.pkg)?.name === name)?.pkg
    const p = id && byId.get(id)
    if (!p) throw new Error(`${owner.name} links no ${name}`)
    return p
  }
  const host = dep(root, "entaxis-host-web")
  const cir = dep(root, "cir-run-web")
  const cirHost = dep(cir, "entaxis-host-web")
  return {host, cir, cirHost}
}

const revision = p => (/#([0-9a-f]{40})$/.exec(p.source ?? "") ?? [])[1] ?? "unknown"
const dir = p => path.dirname(p.manifest_path)

if (mode === "dirs") {
  const {host, cir, cirHost} = packages(args[0])
  console.log([dir(host), dir(cir), dir(cirHost)].join("\n"))
} else if (mode === "record") {
  const [out, file] = args
  const {host, cir, cirHost} = packages(file)
  const files = {}
  for (const name of readdirSync(out).sort()) {
    if (name === "run-host.json") continue
    const bytes = readFileSync(path.join(out, name))
    files[name] = {bytes: bytes.length, sha256: createHash("sha256").update(bytes).digest("hex")}
  }
  const record = {
    schema: "run-host/1",
    host: {repository: "https://github.com/entaxis/entaxis-host", revision: revision(host)},
    interpreter: {
      repository: "https://github.com/entaxis/cir",
      revision: revision(cir),
      host: revision(cirHost),
      ...(files["cir_run_web_bg.wasm"] ? {} : {
        pending: `cir-run-web links entaxis-host-web at ${revision(cirHost)}, whose page module the pinned one refuses (host-mismatch): no interpreter until cir's pin links ${revision(host)}`,
      }),
    },
    files,
  }
  writeFileSync(path.join(out, "run-host.json"), JSON.stringify(record, null, 2) + "\n")
  for (const [name, f] of Object.entries(files)) console.log(`${name} ${f.bytes} bytes sha256:${f.sha256}`)
} else {
  console.error("usage: node locate.mjs dirs <metadata.json> | record <out dir> <metadata.json>")
  process.exit(2)
}
