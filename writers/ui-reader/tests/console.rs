//! The reader over the seven console screens (records/console-design.md
//! §1.2, §5.2): its units are the expected units of writers/fixtures/console
//! byte for byte; they check with `.model/`, `console/console.spec` and the
//! kit's names; every declaration has its provenance and every construct its
//! coverage, at the bytes its kind says. The answer is also written to
//! build/writers/console-units/ for review.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_protocol::{File, ReaderAnswer, ReaderRequest, Status};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The files of `dir` with `ext`, sorted, as `dir/<name>`.
fn files(dir: &str, ext: &str) -> Vec<String> {
    let mut out: Vec<String> = std::fs::read_dir(root().join(dir))
        .unwrap_or_else(|e| panic!("{dir}: {e}"))
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(ext) && n != ext)
        .map(|n| format!("{dir}/{n}"))
        .collect();
    out.sort();
    out
}

/// The request `spec read jsx console/screens` sends: every file, sorted.
fn request() -> ReaderRequest {
    let inputs = files("console/screens", ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path,
        })
        .collect();
    ReaderRequest::new("jsx", inputs)
}

fn answer() -> (ReaderRequest, ReaderAnswer) {
    let request = request();
    let answer = ui_reader::read(&request);
    (request, answer)
}

#[test]
fn the_screens_read_into_the_expected_units() {
    let (request, answer) = answer();
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    let out = root().join("build/writers/console-units");
    std::fs::create_dir_all(&out).expect("build/writers/console-units");
    for unit in &answer.units {
        std::fs::write(out.join(&unit.path), &unit.text).expect("a unit written for review");
    }
    let expected = files("writers/fixtures/console", ".spec");
    let names: Vec<String> = answer
        .units
        .iter()
        .map(|u| format!("writers/fixtures/console/{}", u.path))
        .collect();
    let mut sorted = names.clone();
    sorted.sort();
    assert_eq!(sorted, expected, "one expected unit per screen");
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
        "units differ from writers/fixtures/console; see build/writers/console-units"
    );
}

#[test]
fn the_units_check_and_every_declaration_has_its_provenance() {
    let (_, answer) = answer();
    let mut sources: Vec<SourceFile> = files(".model", ".spec")
        .into_iter()
        .chain([
            "console/console.spec".to_string(),
            "writers/fixtures/kit-stubs/kit.spec".to_string(),
        ])
        .map(|name| SourceFile {
            text: text(&name),
            name,
        })
        .collect();
    sources.extend(answer.units.iter().map(|u| SourceFile {
        name: format!("units/{}", u.path),
        text: u.text.clone(),
    }));
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {} {:?}", d.code, d.message, d.span))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    let model = checked.model.expect("a model");
    assert_eq!(
        answer.provenance_problems(&model, |u| format!("units/{u}")),
        Vec::<String>::new()
    );
}

#[test]
fn coverage_maps_every_construct_and_keeps_summaries_as_comments() {
    let (_, answer) = answer();
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 7);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    let declarations = answer.provenance.len();
    println!(
        "read jsx: {} units, {declarations} declarations; coverage {mapped} mapped, {comments} as comments, 0 refused",
        answer.units.len()
    );
    assert!(answer.coverage.entries.iter().all(|c| c.kind.is_some()));
}

/// The instances of a unit: name to (type, fields).
fn instances(unit: &str) -> BTreeMap<String, (String, BTreeMap<String, String>)> {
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

/// The text a spec text literal holds.
fn literal(v: &str) -> String {
    let inner = v
        .strip_prefix('"')
        .and_then(|v| v.strip_suffix('"'))
        .expect("a text literal");
    inner
        .replace("\\\"", "\"")
        .replace("\\n", "\n")
        .replace("\\\\", "\\")
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer();
    let units: BTreeMap<&str, &str> = answer
        .units
        .iter()
        .map(|u| (u.path.as_str(), u.text.as_str()))
        .collect();
    for p in &answer.provenance {
        let src = request.input(&p.source.file).expect("an input");
        let bytes = &src[p.source.start.unwrap() as usize..p.source.end.unwrap() as usize];
        let name = p.node.strip_prefix("instance:").expect("an instance");
        let (ty, fields) = &instances(units[p.unit.as_str()])[name];
        match ty.as_str() {
            "Component" => assert_eq!(bytes, src, "{name}"),
            "Body" if fields["form"] != "TextRuns" => {
                assert!(
                    bytes.starts_with('<') && bytes.ends_with('>'),
                    "{name}: {bytes}"
                )
            }
            "Call" | "Element" | "Choose" | "Repeat" | "Query" => {
                assert!(
                    bytes.starts_with('<') && bytes.ends_with('>'),
                    "{name}: {bytes}"
                )
            }
            "Semantics" | "Appearance" => {
                assert!(
                    bytes.starts_with('<') && bytes.ends_with('>') && !bytes.contains("</"),
                    "{name}: {bytes}"
                )
            }
            "Binding" => assert_eq!(bytes, literal(&fields["expression"]), "{name}"),
            "Run" if fields["form"] == "Literal" => {
                assert_eq!(bytes, literal(&fields["literal"]), "{name}")
            }
            "Run" => assert!(
                bytes.starts_with('{') && bytes.ends_with('}'),
                "{name}: {bytes}"
            ),
            "Parameter" => assert_eq!(
                bytes,
                format!(
                    "{}: {}",
                    literal(&fields["name"]),
                    literal(&fields["valueType"])
                ),
                "{name}"
            ),
            "Argument" => assert!(
                bytes.starts_with(&format!(
                    "{}{}",
                    literal(&fields["parameter"]),
                    if name.contains("_x_") { ": " } else { "=" }
                )),
                "{name}: {bytes}"
            ),
            "EventBinding" => assert!(
                bytes.starts_with(&format!("on{}=", fields["event"])),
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
            | "control:query" => bytes.starts_with('<') && bytes.ends_with('>'),
            "attribute:text" => bytes.ends_with('"') && bytes.contains("=\""),
            "attribute:expression" | "attribute:key" | "attribute:event" => {
                bytes.ends_with('}') && bytes.contains("={")
            }
            "literal" | "text:literal" => {
                !bytes.is_empty() && !bytes.contains(['"', '{', '}', '<'])
            }
            "text:expression" => bytes.starts_with('{') && bytes.ends_with('}'),
            k if k.starts_with("expression:") => !bytes.starts_with('{') && !bytes.ends_with('}'),
            "argument:named" => bytes.contains(": "),
            "parameter" => bytes.contains(": ") && !bytes.contains('\n'),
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

#[test]
fn typeview_has_the_provenance_of_the_design() {
    let (_, answer) = answer();
    let of = |node: &str| {
        answer
            .provenance
            .iter()
            .find(|p| p.unit == "TypeView.spec" && p.node == format!("instance:{node}"))
            .map(|p| {
                (
                    p.source.file.as_str(),
                    p.source.start.unwrap(),
                    p.source.end.unwrap(),
                )
            })
            .unwrap_or_else(|| panic!("no provenance of {node}"))
    };
    let file = "console/screens/TypeView.jsx";
    for (node, start, end) in [
        ("typeView", 0, 1210),
        ("typeView_p_type", 91, 112),
        ("typeView_n0", 117, 1209),
        ("typeView_n0_a_id", 124, 140),
        ("typeView_n2_of", 198, 209),
        ("typeView_n4_r0", 301, 313),
        ("typeView_n4_r0_v", 302, 312),
        ("typeView_n4_r1", 313, 315),
        ("typeView_n5", 352, 431),
        ("typeView_n5_test", 362, 373),
    ] {
        assert_eq!(of(node), (file, start, end), "{node}");
    }
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer();
    assert_eq!(ui_reader::read(&request), first);
}

#[test]
fn the_kit_is_the_components_of_kit() {
    let mut names: Vec<String> = files("kit", ".jsx")
        .iter()
        .map(|p| {
            p.trim_start_matches("kit/")
                .trim_end_matches(".jsx")
                .to_string()
        })
        .collect();
    names.sort();
    assert_eq!(names, ui_reader::KIT);
}

#[test]
fn a_kit_component_is_no_input_component() {
    let inputs = files("kit", ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path,
        })
        .collect();
    let answer = ui_reader::read(&ReaderRequest::new("jsx", inputs));
    assert!(answer.units.is_empty());
    let named: Vec<&str> = answer
        .diagnostics
        .iter()
        .filter(|d| d.message.starts_with("file: the kit has a component named"))
        .map(|d| d.span.as_ref().expect("a span").file.as_str())
        .collect();
    assert_eq!(named.len(), 17, "{:#?}", answer.diagnostics);
}

#[test]
fn an_option_is_refused_and_another_file_is_a_note() {
    let mut request = request();
    request.options.insert("theme".into(), "dark".into());
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-invalid");

    let mut request = self::request();
    request.inputs.push(File {
        path: "console/screens/README.txt".into(),
        text: "Notes.\n".into(),
    });
    let answer = ui_reader::read(&request);
    assert_eq!(answer.units.len(), 7);
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-out-of-scope");
    assert_eq!(
        answer.diagnostics[0].severity,
        spec_protocol::Severity::Note
    );
    assert_eq!(answer.problems(&request), Vec::<String>::new());
}
