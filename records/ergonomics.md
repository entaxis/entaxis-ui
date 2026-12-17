# Ergonomics baseline of Entaxis UI 0.6.0

This record measures the published release `ui-v0.6.0+entaxis.0.7.3`
before the move from `entaxis:systems/1` to Entaxis Spec. The owner's rule
of 2026-12-17 says no feature may be lost, ergonomics included. A later
phase that makes a number below worse needs the owner's decision.

Measured on 2026-12-17 on a Linux x86_64 workstation with the released
Linux x86_64 add-on and the Entaxis 0.7.3 runtime. No local build was used.
`<release>` is the unpacked Entaxis 0.7.3 directory, `<addon>` the unpacked
add-on and `<project>` a scratch directory.

## Baseline

| Measure | 0.6.0 |
| --- | --- |
| Install: commands in the README block | 7, plus 4 manual steps |
| Install: downloaded bytes | 48,779,368 in 3 files |
| Install: unpacked bytes | 154,655,459 in 1,660 files and 1 link |
| First page: commands to a built page | 2 (`init`, `build`) |
| First page: source files and lines | 1 file, 13 lines, 238 bytes |
| `entaxis-ui --help` against `CLI.txt` | byte-identical |
| `build`, init project, median of 5 | 69 ms (65–70 ms) |
| `build`, `website/hello`, median of 5 | 66 ms (62–81 ms) |
| Browser interpreter | 4,175,593 bytes gzip |
| Built `website/hello` site | 7,102 bytes in 2 files |
| Errors with exit code 1 | 3 of 3 |
| Errors that name file and line | 0 of 3 |

## 1. Install

The README section "Build a page" is the install path. The Get started page
links to it and adds no other steps.

Manual steps without a command in the README:

1. Download the Entaxis 0.7.3 archive for the target.
2. Extract it into a fresh directory. The README gives no checksum step for it.
3. Download the add-on archive and its `.sha256` file into that directory.
4. Open a terminal there.

The shell block has 7 commands on 7 lines, including 2 variable assignments:

```sh
target=x86_64-unknown-linux-gnu
archive="entaxis-ui-0.6.0-$target.tar.gz"
sha256sum -c "$archive.sha256" &&
tar -xzf "$archive"
export ENTAXIS_HOME="$PWD"
export PATH="$ENTAXIS_HOME/bin:$PATH"
cd ..
```

The first page then takes `entaxis-ui init hello` and `entaxis-ui build hello`.

| File | Bytes |
| --- | ---: |
| `entaxis-0.7.3-x86_64-unknown-linux-gnu.tar.gz` | 36,746,820 |
| `entaxis-ui-0.6.0-x86_64-unknown-linux-gnu.tar.gz` | 12,032,433 |
| `entaxis-ui-0.6.0-x86_64-unknown-linux-gnu.tar.gz.sha256` | 115 |
| Downloaded | 48,779,368 |

| Unpacked | Files | Bytes |
| --- | ---: | ---: |
| Entaxis 0.7.3 | 1,575 | 138,797,270 |
| UI add-on | 85 and 1 link | 15,858,189 |
| Total | 1,660 and 1 link | 154,655,459 |

`sha256sum -c` printed `OK` for the add-on. The Entaxis archive digest
`415402c8…a594e96b` matches the published asset, and `lib/entaxis_systems.wasm`
matches the digest in its `release.json`. The Entaxis size comes from the
release metadata and the unpacked copy.

The measurement unpacked the add-on into its own directory `<addon>` instead
of the Entaxis directory, because `<release>` was read-only. `ENTAXIS_HOME`
was `<release>`, `PATH` started with `<addon>/bin` and `<release>/bin`.
The launcher finds the release through `ENTAXIS_HOME`. Studio was not
exercised, so this split layout is verified only for the commands below.

## 2. First project

In an empty `<project>`:

| Command | Exit | Output | Files written |
| --- | ---: | --- | --- |
| `entaxis-ui init hello` | 0 | none | `hello/index.spec` |
| `entaxis-ui build hello` | 0 | `build/site/index.html` | `build/site/index.html`, `build/site/theme.css`, `build/.site.entaxis-ui` |
| `entaxis-ui render hello` | 0 | the page HTML, 289 bytes | none |

| File | Lines | Bytes |
| --- | ---: | ---: |
| `hello/index.spec` | 13 | 238 |
| `build/site/index.html` | 2, no final newline | 289 |
| `build/site/theme.css` | 99 | 6,811 |
| `build/.site.entaxis-ui` | binary receipt | 32 |

`hello/index.spec` is byte-identical to `website/hello/index.spec`.
The page has no scripts. `render` prints the same bytes as the built
`index.html`. A second `entaxis-ui init hello` exits 1 with
`entaxis-ui: open hello/index.spec: file exists`.

## 3. CLI surface

`entaxis-ui --help`, `entaxis-ui help` and `entaxis-ui` without arguments
print the same text and exit 0. It is byte-identical to `CLI.txt` at the
release commit `3d6f3d7` and on this branch.

| `CLI.txt` entry | Binary |
| --- | --- |
| `init DIR` | match |
| `build` | match |
| `render` | match |
| `tree` | match |
| `info` | match |
| `test` | match |
| `dev --ui` | match |
| `test . --ui` | match, same action as `test` |
| `simulate` | match |
| `derive` | match |
| `random-walk` | match |
| `optimize` | match |
| `hill-climb` | match |

The 13 entries name 12 actions. Every action except `init` parses the same
11 options, with one or two dashes. `entaxis-ui build --help` lists them on
standard error and exits 0.

| Option | In `CLI.txt` | Binary default |
| --- | --- | --- |
| `--out DIR` | yes | build: `build/site` |
| `--page PATH` | yes | `index.html` |
| `--ui` | yes | false |
| `--port N` | yes | chosen by Entaxis |
| `--no-open` | yes | false |
| `--system package/System` | yes | from the project |
| `--scenario NAME` | yes | from the project |
| `--param key=value` | yes | none, repeatable |
| `--walks N` | yes, no default | 20 |
| `--depth N` | no, used in the README | 4 |
| `--objective NAME` | no | `compact` |

Differences: `--depth` and `--objective` are accepted but missing from
`CLI.txt`. `CLI.txt` gives no default for `--walks`. There is no `--version`.
`entaxis-ui --version` and an unknown command print
`entaxis-ui: unknown-command` and exit 1. The version is in
`<addon>/entaxis-ui/release.json`. An unknown option prints the flag usage
and `entaxis-ui: flag provided but not defined: -bogus`, exit 1.

## 4. Times

`entaxis-ui build <project> --out <fresh directory>`, 5 runs each, one at a
time. Each run went through the workstation's shared build queue. The outer
time includes queueing and dispatch and nothing was subtracted from it.
The inner time covers the command alone, for reference. These are local
observations on a Linux x86_64 workstation with warm caches, not portable limits.

| Project | Outer median | Outer range | Inner median | Inner range |
| --- | ---: | ---: | ---: | ---: |
| init project | 69 ms | 65–70 ms | 54 ms | 52–55 ms |
| `website/hello` | 66 ms | 62–81 ms | 50 ms | 49–64 ms |

| Run | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| init project, outer ms | 65 | 67 | 69 | 69 | 70 |
| `website/hello`, outer ms | 81 | 66 | 63 | 62 | 67 |

All 10 runs exited 0 and produced byte-identical sites per project.

## 5. Weights

| Release file | Bytes |
| --- | ---: |
| `bin/entaxis-ui` launcher | 10,152,740 |
| `bin/entaxis-ui-host` command planner | 486,332 |
| `entaxis-ui/browser/website/runtime/entaxis_systems.wasm.gz` interpreter | 4,175,593 |
| `entaxis-ui/browser/website/assets/interpreter.js` | 2,005 |
| `entaxis-ui/browser/runner/assets/observation.js` | 18,585 |
| `entaxis-ui/browser/runner/assets/preview.js` | 11,730 |
| `entaxis-ui/browser/runner/plan.mjs` | 43,466 |
| `entaxis-ui/browser/targets/web/*.mjs`, 4 files | 201,454 |
| `entaxis-ui/browser/**/*.spec`, 68 files | 690,879 |
| `entaxis-ui/examples/books`, 2 files | 6,089 |
| Notices, licenses and `release.json`, 4 files | 69,316 |
| Add-on total | 15,858,189 |

The interpreter decompresses to 12,261,184 bytes, byte-identical to
`<release>/lib/entaxis_systems.wasm`. The launcher embeds the same
4,175,593 gzip bytes, so the add-on carries the interpreter twice.

| Built site | Files | Bytes |
| --- | ---: | ---: |
| `website/hello`: `index.html` 289, `theme.css` 6,813 | 2 | 7,102 |
| init project: `index.html` 289, `theme.css` 6,811 | 2 | 7,100 |

The 32-byte receipt beside each site directory is not counted.

## 6. Error ergonomics

Each case is a copy of the init project built with
`entaxis-ui build <project> --out <fresh directory>`. Standard output was
empty and no output directory was created in all three cases.

**Missing `index.spec`**, an empty project directory. Exit 1.

```text
entaxis-ui: stat missing/index.spec: no such file or directory
```

**Type error**, `<Welcome name={42} />` where `name: String`. Exit 1.

```text
Error: entaxis-ui-starter/Site publish: ["step 0 build: refused invalid-view: let.d.view.code == '' && valid_page(let.d.view.root, [], []), expected accepted","end: expected contains(default(state.files['index.html'], ''), '<main>')","end: expected len(default(state.files['theme.css'], '')) > 0 (left 0, right 0)","end: expected len(state.trees) == 1 (left 0, right 1)"]
entaxis-ui: exit status 1
```

**Unknown element**, `<Greeting id="hi">Hello</Greeting>` in `Index`. Exit 1.

```text
Error: entaxis-ui-starter/Site is set aside: its package or one it uses has problems
ES450 components[app/Index]: Greeting is no element kind of the vocabulary nor a component
entaxis-ui: exit status 1
```

The missing file names the path. The unknown element names the component
and the tag, with code ES450, but no file or line. The type error names
neither the file, the attribute, the expected type nor a code. It shows
internal starter assertions instead.
