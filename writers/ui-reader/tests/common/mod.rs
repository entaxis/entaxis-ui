//! What the reader's tests share: the repository's files, the requests
//! `spec read jsx` sends, the check of units with `writers/fixtures/model-01/`, and the rule
//! that every provenance and coverage range holds the bytes its kind says
//! (records/console-design.md §3.4, §5.2).

#![allow(dead_code)]

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_protocol::{File, Model, ReaderAnswer, ReaderRequest, Status};

pub fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The components the published protocols read, under the directory their
/// requests name: the texts of 2026-12-22, frozen as the model they are read
/// with is (writers/fixtures/model-01). The active components belong to the
/// Spec 0.3 package and may use what that model does not declare
/// (records/spec-0.3.md).
const PUBLISHED: [(&str, &str); 2] = [
    ("kit", "writers/fixtures/jsx/kit"),
    ("console/screens", "writers/fixtures/jsx/console"),
];

fn stored(rel: &str) -> PathBuf {
    let dir = PUBLISHED.iter().find_map(|(named, kept)| {
        let rest = rel.strip_prefix(named)?;
        (rest.is_empty() || rest.starts_with('/')).then(|| format!("{kept}{rest}"))
    });
    root().join(dir.as_deref().unwrap_or(rel))
}

pub fn text(rel: &str) -> String {
    std::fs::read_to_string(stored(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The active `.jsx` files of `dir`, not the published copy `request` reads.
pub fn active(dir: &str) -> Vec<File> {
    names_in(&root().join(dir), ".jsx")
        .into_iter()
        .map(|name| File {
            path: format!("{dir}/{name}"),
            text: std::fs::read_to_string(root().join(dir).join(&name))
                .unwrap_or_else(|e| panic!("{dir}/{name}: {e}")),
        })
        .collect()
}

fn names_in(dir: &Path, ext: &str) -> Vec<String> {
    let mut out: Vec<String> = std::fs::read_dir(dir)
        .unwrap_or_else(|e| panic!("{}: {e}", dir.display()))
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(ext) && n != ext)
        .collect();
    out.sort();
    out
}

/// The files of `dir` with `ext`, sorted, as `dir/<name>`.
pub fn files(dir: &str, ext: &str) -> Vec<String> {
    names_in(&stored(dir), ext)
        .into_iter()
        .map(|n| format!("{dir}/{n}"))
        .collect()
}

/// The `--with` sources of `spec read jsx <dir>` (records/console-design.md
/// §2.5): what the units join and are checked with, the IR and the sources
/// the components name (the transport of their uses and actions, the kit's
/// units as the reader writes them from kit/, a fixture's own types).
pub fn with_of(dir: &str) -> &'static [&'static str] {
    match dir {
        "kit" => &["writers/fixtures/model-01"],
        "console/screens" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/console-01/console.spec",
            "writers/fixtures/kit",
        ],
        "writers/fixtures/jsx/scope" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/scope/machine.spec",
        ],
        "writers/fixtures/jsx/trace" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/trace/transport.spec",
        ],
        "writers/fixtures/jsx/studio" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/studio/transport.spec",
        ],
        "writers/fixtures/jsx/tones" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/tones/transport.spec",
        ],
        "writers/fixtures/jsx/machine" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/machine/transport.spec",
        ],
        "writers/fixtures/jsx/marks" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/marks/transport.spec",
        ],
        "writers/fixtures/jsx/livegraph" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/livegraph/transport.spec",
        ],
        "writers/fixtures/jsx/messages" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/messages/transport.spec",
        ],
        "writers/fixtures/jsx/report" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/report/transport.spec",
        ],
        "writers/fixtures/jsx/editor" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/editor/transport.spec",
        ],
        "writers/fixtures/jsx/workbench" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/workbench/transport.spec",
        ],
        "writers/fixtures/jsx/records" | "writers/fixtures/jsx/records/refused" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/records/model.spec",
        ],
        "writers/fixtures/jsx/stamp" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/stamp/model.spec",
        ],
        "writers/fixtures/jsx/run" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/run/transport.spec",
        ],
        "writers/fixtures/jsx/links" => &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            "writers/fixtures/jsx/links/model.spec",
        ],
        _ => &["writers/fixtures/model-01", "writers/fixtures/kit"],
    }
}

/// The name of the source `rel` for the checker: its path, against whose
/// directory the checker resolves a resource the source declares (spec
/// docs/resources.md §2), such as the program of a run in the page
/// (records/run-host-design.md §5.1).
fn located(rel: &str) -> String {
    root().join(rel).display().to_string()
}

/// The `.spec` files of `with`: a directory gives its own, sorted.
pub fn sources(with: &[&str]) -> Vec<String> {
    with.iter()
        .flat_map(|w| {
            if w.ends_with(".spec") {
                vec![w.to_string()]
            } else {
                files(w, ".spec")
            }
        })
        .collect()
}

/// The model a reader's request carries (spec-plugin/2 on) for the `--with` sources
/// `with` (spec docs/plugins.md §6.5): those sources checked by themselves, each
/// named by its path, against whose directory the checker resolves a resource
/// it declares (spec docs/resources.md §2).
pub fn model_of(with: &[&str]) -> Model {
    let sources: Vec<SourceFile> = sources(with)
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name: located(&name),
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {} {:?}", d.code, d.message, d.span))
        .collect();
    assert_eq!(
        errors,
        Vec::<String>::new(),
        "the --with sources {with:?} check"
    );
    checked.model.expect("a model")
}

/// The package the units of `spec read jsx <dir>` declare, its option
/// `package` (records/console-design.md D73): the kit's `ui::kit`, the
/// console's `ui::console`, a fixture's the name of its directory.
pub fn package_of(dir: &str) -> &str {
    match dir {
        "kit" => "ui::kit",
        "console/screens" => "ui::console",
        _ => dir.rsplit('/').next().expect("a directory"),
    }
}

/// A request of `inputs` with the option `package` and no model.
pub fn request_in(inputs: Vec<File>, package: &str) -> ReaderRequest {
    let mut request = ReaderRequest::new("jsx", inputs);
    request
        .options
        .insert(ui_reader::PACKAGE.into(), package.into());
    request
}

/// A request of `inputs` with the option `package` and the model of the
/// `--with` sources `with`.
pub fn request_with(inputs: Vec<File>, with: &[&str], package: &str) -> ReaderRequest {
    let mut request = request_in(inputs, package);
    request.model = Some(model_of(with));
    request
}

/// The request `spec read jsx <dir> --option package=<package_of(dir)>`
/// sends: every `.jsx` file, sorted, and the model of its `--with` sources.
pub fn request(dir: &str) -> ReaderRequest {
    let inputs = files(dir, ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path,
        })
        .collect();
    request_with(inputs, with_of(dir), package_of(dir))
}

/// The reader's answer to `spec read jsx <dir>`.
pub fn answer(dir: &str) -> (ReaderRequest, ReaderAnswer) {
    let request = request(dir);
    let answer = ui_reader::read(&request);
    (request, answer)
}

/// The answer's units are the expected units of `fixtures` byte for byte;
/// they are also written to `review` for review. `UI_READER_BLESS=1` writes
/// the expected units anew first, as `UI_WEB_BLESS` does the writer's golden
/// pages: the capture of a fixture, read in review before it is committed.
pub fn assert_expected_units(answer: &ReaderAnswer, fixtures: &str, review: &str) {
    let out = root().join(review);
    std::fs::create_dir_all(&out).unwrap_or_else(|e| panic!("{review}: {e}"));
    for unit in &answer.units {
        std::fs::write(out.join(&unit.path), &unit.text).expect("a unit written for review");
    }
    if std::env::var_os("UI_READER_BLESS").is_some() {
        let expected = root().join(fixtures);
        std::fs::create_dir_all(&expected).unwrap_or_else(|e| panic!("{fixtures}: {e}"));
        for unit in &answer.units {
            std::fs::write(expected.join(&unit.path), &unit.text).expect("an expected unit");
        }
    }
    let expected = files(fixtures, ".spec");
    let names: Vec<String> = answer
        .units
        .iter()
        .map(|u| format!("{fixtures}/{}", u.path))
        .collect();
    let mut sorted = names.clone();
    sorted.sort();
    assert_eq!(sorted, expected, "one expected unit per component");
    let differ: Vec<&str> = answer
        .units
        .iter()
        .zip(&names)
        .filter(|(u, path)| text(path) != u.text)
        .map(|(u, _)| u.path.as_str())
        .collect();
    assert_eq!(
        differ,
        Vec::<&str>::new(),
        "units differ from {fixtures}; see {review}"
    );
}

/// The units of `answers`, named `<dir>/<path>`, check with `writers/fixtures/model-01/` and
/// `with` as one unit with no error, and every declaration has its
/// provenance. A source of `with` is named by its path, against whose
/// directory the checker resolves a resource it declares (spec
/// docs/resources.md §2; records/console-design.md D172).
pub fn assert_check(answers: &[(&str, &ReaderAnswer)], with: &[&str]) {
    let beside = sources(with);
    let mut sources: Vec<SourceFile> = files("writers/fixtures/model-01", ".spec")
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name: located(&name),
        })
        .collect();
    sources.extend(beside.into_iter().map(|name| SourceFile {
        text: text(&name),
        name: root().join(&name).display().to_string(),
    }));
    for (dir, answer) in answers {
        sources.extend(answer.units.iter().map(|u| SourceFile {
            name: format!("{dir}/{}", u.path),
            text: u.text.clone(),
        }));
    }
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {} {:?}", d.code, d.message, d.span))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    let model = checked.model.expect("a model");
    for (dir, answer) in answers {
        assert_eq!(
            answer.provenance_problems(&model, |u| format!("{dir}/{u}")),
            Vec::<String>::new()
        );
    }
}

/// The package a unit declares (D73): its `package` line.
pub fn package_in(unit: &str) -> &str {
    unit.lines()
        .find_map(|l| l.strip_prefix("package "))
        .expect("a package line")
}

/// The instance `name` of a unit of `package` as the model and the
/// provenance name it: qualified.
pub fn node(package: &str, name: &str) -> String {
    format!("instance:{package}::{name}")
}

/// The instances of a unit: name to (type, fields).
pub fn instances(unit: &str) -> BTreeMap<String, (String, BTreeMap<String, String>)> {
    let mut out = BTreeMap::new();
    let mut current: Option<(String, String, BTreeMap<String, String>)> = None;
    for line in unit.lines() {
        if let Some((name, ty)) = line.strip_suffix(" {").and_then(|l| l.split_once(" : ")) {
            current = Some((name.into(), ty.into(), BTreeMap::new()));
        } else if line == "}" {
            let (name, ty, fields) = current.take().expect("an open instance");
            out.insert(name, (ty, fields));
        } else if let (Some(c), Some((k, v))) = (current.as_mut(), line.trim().split_once(" = ")) {
            c.2.insert(k.into(), v.into());
        }
    }
    out
}

/// `source` with each duration literal of a JSX expression written as spec
/// writes it, its milliseconds (contracts §1: `1.5s` is `1500ms`, `90s`
/// `90000ms`; records/console-design.md D148); every other byte as it is.
pub fn canonical_durations(source: &str) -> String {
    let b = source.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < b.len() {
        // A text literal is copied as it is, escapes and all.
        if b[i] == b'"' {
            let mut j = i + 1;
            while j < b.len() && b[j] != b'"' {
                j += if b[j] == b'\\' { 2 } else { 1 };
            }
            let end = (j + 1).min(b.len());
            out.push_str(&source[i..end]);
            i = end;
            continue;
        }
        let after_word = i > 0 && (b[i - 1].is_ascii_alphanumeric() || b"_.".contains(&b[i - 1]));
        if !b[i].is_ascii_digit() || after_word {
            let c = source[i..].chars().next().expect("a character");
            out.push(c);
            i += c.len_utf8();
            continue;
        }
        let end = (i..b.len())
            .find(|&j| !(b[j].is_ascii_alphanumeric() || b[j] == b'.'))
            .unwrap_or(b.len());
        let word = &source[i..end];
        let unit = word.trim_start_matches(|c: char| c.is_ascii_digit() || c == '.');
        let factor: Option<u128> = match unit {
            "ms" => Some(1),
            "s" => Some(1_000),
            "m" => Some(60_000),
            "h" => Some(3_600_000),
            _ => None,
        };
        match factor {
            Some(factor) => {
                let numeral = &word[..word.len() - unit.len()];
                let (whole, fraction) = numeral.split_once('.').unwrap_or((numeral, ""));
                let scale = 10u128.pow(fraction.len() as u32);
                let given = (whole.parse::<u128>().unwrap() * scale
                    + format!("0{fraction}").parse::<u128>().unwrap())
                    * factor;
                out.push_str(&format!("{}ms", given / scale));
            }
            None => out.push_str(word),
        }
        i = end;
    }
    out
}

/// The text a spec text literal holds.
pub fn literal(v: &str) -> String {
    let inner = v
        .strip_prefix('"')
        .and_then(|v| v.strip_suffix('"'))
        .expect("a text literal");
    inner
        .replace("\\\"", "\"")
        .replace("\\n", "\n")
        .replace("\\\\", "\\")
}

/// The summary line `spec read jsx` prints for `answer` (spec
/// docs/plugins.md §6.5): units, declarations, the other nodes with a
/// provenance entry when there are any, and the coverage.
pub fn summary(answer: &ReaderAnswer) -> String {
    let declarations = answer
        .provenance
        .iter()
        .filter(|p| !p.node.contains('/'))
        .count();
    let others = answer.provenance.len() - declarations;
    let others = if others > 0 {
        format!(", {others} other nodes")
    } else {
        String::new()
    };
    let (mapped, comments, refused) = answer.coverage.counts();
    format!(
        "read jsx: {} units, {declarations} declarations{others}; coverage {mapped} mapped, \
         {comments} as comments, {} refused",
        answer.units.len(),
        refused.values().sum::<usize>()
    )
}

/// Every provenance and coverage range of `answer` holds what its kind
/// says: a declaration's the construct it was read from, a value's (S-3)
/// the literal text of the field it names.
pub fn assert_spans(request: &ReaderRequest, answer: &ReaderAnswer) {
    let units: BTreeMap<&str, &str> = answer
        .units
        .iter()
        .map(|u| (u.path.as_str(), u.text.as_str()))
        .collect();
    for p in &answer.provenance {
        let src = request.input(&p.source.file).expect("an input");
        let bytes = &src[p.source.start.unwrap() as usize..p.source.end.unwrap() as usize];
        let node = p.node.strip_prefix("instance:").expect("an instance");
        let own = format!("{}::", package_in(units[p.unit.as_str()]));
        let node = node
            .strip_prefix(&own)
            .expect("a name of the unit's package");
        if let Some((name, field)) = node.split_once("/value:") {
            let (ty, fields) = &instances(units[p.unit.as_str()])[name];
            let value = &fields[field];
            let expected = match (ty.as_str(), field) {
                ("Element", "id" | "as")
                | ("Call", "as")
                | ("Repeat", "item")
                | ("Query", "as")
                | ("ProgramScope", "as")
                | ("Parameter", "default") => literal(value),
                ("Query" | "Element", "source") | ("ProgramScope", "run") => value.clone(),
                other => panic!("{node}: a value of {other:?}"),
            };
            assert_eq!(bytes, expected, "{node}");
            continue;
        }
        let name = node;
        let (ty, fields) = &instances(units[p.unit.as_str()])[name];
        let tagged = bytes.starts_with('<') && bytes.ends_with('>');
        match ty.as_str() {
            "Component" => assert_eq!(bytes, src, "{name}"),
            "Body" if fields["form"] == "SlotRef" => assert_eq!(bytes, "{children}", "{name}"),
            "Body" if fields["form"] != "TextRuns" => assert!(tagged, "{name}: {bytes}"),
            "Call" | "Element" | "Choose" | "Repeat" | "Query" | "ProgramScope" => {
                assert!(tagged, "{name}: {bytes}")
            }
            "Semantics" | "Appearance" | "Diagram" => {
                assert!(tagged && !bytes.contains("</"), "{name}: {bytes}")
            }
            // A duration literal is written in its canonical text, its
            // milliseconds (`1.5s` is `1500ms`, records/console-design.md D148).
            "Binding" => assert_eq!(
                canonical_durations(bytes),
                literal(&fields["expression"]),
                "{name}"
            ),
            "Run" if fields["form"] == "Literal" => {
                assert_eq!(bytes, literal(&fields["literal"]), "{name}")
            }
            "Run" if fields["form"] == "SlotRef" => assert_eq!(bytes, "{children}", "{name}"),
            "Run" => assert!(
                bytes.starts_with('{') && bytes.ends_with('}'),
                "{name}: {bytes}"
            ),
            "SlotRef" => assert_eq!(bytes, "{children}", "{name}"),
            "Parameter" => assert_eq!(
                bytes,
                format!(
                    "{}: {}{}",
                    literal(&fields["name"]),
                    literal(&fields["valueType"]),
                    fields
                        .get("default")
                        .map(|d| format!(" = \"{}\"", literal(d)))
                        .unwrap_or_default()
                ),
                "{name}"
            ),
            "SlotDecl" => assert_eq!(
                bytes,
                format!("{}: html", literal(&fields["name"])),
                "{name}"
            ),
            // An argument of an action or of a message is named, one of a
            // call or a query an attribute.
            "Argument" => assert!(
                bytes.starts_with(&format!(
                    "{}{}",
                    literal(&fields["parameter"]),
                    if name.contains("_x_") || name.contains("_message_") {
                        ": "
                    } else {
                        "="
                    }
                )),
                "{name}: {bytes}"
            ),
            // A message the runtime fills is its attribute, `<code>Message`;
            // one filled when the page is built its call (D83).
            "MessageText" => assert!(
                bytes.starts_with(&format!("{}Message=", literal(&fields["code"]))),
                "{name}: {bytes}"
            ),
            "Message" => assert!(
                bytes.starts_with(&format!("{}(", literal(&fields["key"]))) && bytes.ends_with(')'),
                "{name}: {bytes}"
            ),
            "EventBinding" => assert!(
                bytes.starts_with(&format!("on{}=", fields["event"])),
                "{name}: {bytes}"
            ),
            // A link's destination is the attribute that gives its address
            // (records/console-design.md D172).
            "Destination" => assert!(
                fields
                    .keys()
                    .any(|field| bytes.starts_with(&format!("{field}="))),
                "{name}: {bytes}"
            ),
            "SlotFill" | "TextRuns" | "Body" => assert!(!bytes.is_empty(), "{name}"),
            other => panic!("{name}: an instance of {other}"),
        }
    }
    for c in &answer.coverage.entries {
        let src = request.input(&c.source.file).expect("an input");
        let bytes = &src[c.source.start.unwrap() as usize..c.source.end.unwrap() as usize];
        let kind = c.kind.as_deref().expect("a kind");
        let ok = match kind {
            "call" | "element:portable" | "control:if" | "control:else" | "control:each"
            | "control:query" | "control:program" => bytes.starts_with('<') && bytes.ends_with('>'),
            "attribute:text" => bytes.ends_with('"') && bytes.contains("=\""),
            "attribute:expression" | "attribute:key" | "attribute:event" | "attribute:message" => {
                bytes.ends_with('}') && bytes.contains("={")
            }
            // A literal's braces are the placeholders of a message (D83).
            "literal" => {
                !bytes.is_empty()
                    && !bytes.contains(['"', '<'])
                    && jsx_syntax::placeholder_problem(bytes).is_none()
            }
            "text:literal" => !bytes.is_empty() && !bytes.contains(['"', '{', '}', '<']),
            "text:expression" => bytes.starts_with('{') && bytes.ends_with('}'),
            "insertion" | "text:insertion" => bytes == "{children}",
            k if k.starts_with("expression:") => !bytes.starts_with('{') && !bytes.ends_with('}'),
            "argument:named" => bytes.contains(": "),
            "parameter" => bytes.contains(": ") && !bytes.contains('\n'),
            "slot" => bytes == "children: html",
            "field-block:summary" => bytes.starts_with("summary: "),
            "field-block:args" => bytes.starts_with("args:"),
            other => panic!("a coverage kind {other}"),
        };
        assert!(ok, "{kind}: {bytes:?}");
        assert_eq!(
            c.status,
            if kind == "field-block:summary" {
                Status::Comment
            } else {
                Status::Mapped
            }
        );
    }
}
