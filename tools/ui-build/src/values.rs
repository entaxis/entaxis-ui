//! The pages of a model's records, held to what Spec says of the same unit
//! (records/page-values-design.md section 1, R4 and R5). Each value of the
//! board is the one of the state `spec sim --step --initial` prints. The
//! digest a page shows is the one `spec check` prints for the phase `build`,
//! in which a page is built: a digest covers the active contexts, and `spec
//! model --digest` activates none.
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::Write;

use serde_json::Value;

use super::{Build, Result, output, run};

const OUT: &str = "build/writers/values";

const UNITS: [&str; 7] = [
    "writers/fixtures/model-01",
    "writers/fixtures/kit",
    "writers/fixtures/records/Board.spec",
    "writers/fixtures/jsx/records/model.spec",
    "writers/fixtures/jsx/records/page.spec",
    "writers/fixtures/stamp",
    "writers/fixtures/jsx/stamp",
];

/// What the board shows of each record of a type: the element and its text.
/// `{a.b}` is a field read through a reference, `{#a}` the number of items.
const BOARD: [(&str, &str, &str); 10] = [
    ("gov::Board", "board.title", "{title}"),
    (
        "gov::Board",
        "board.lead",
        "Led by {lead.name}, first {first.title}",
    ),
    ("gov::Milestone", "board.{id}.milestone.name", "{title}"),
    (
        "gov::Milestone",
        "board.{id}.milestone.needs",
        "Gaps needed: {#needs}",
    ),
    (
        "gov::Milestone",
        "board.{id}.milestone.plan",
        "{tasks} tasks in {window}, share {share}, fixed: {fixed}",
    ),
    ("gov::Gap", "board.gaps.{id}.gap.title", "{title}"),
    ("gov::Gap", "board.gaps.{id}.gap.status", "{status}"),
    ("gov::Gap", "board.gaps.{id}.gap.owner", "{owner.name}"),
    ("gov::Gap", "board.gaps.{id}.gap.needs", "{#needs}"),
    ("gov::Gap", "board.gaps.{id}.gap.note", "{note}"),
];

type Texts = BTreeMap<String, String>;

/// The field at the end of `path`, or an error when the state has no value.
fn field<'a>(state: &'a Value, mut record: &'a str, path: &str) -> Result<&'a Value> {
    let mut value = &Value::Null;
    for name in path.split('.') {
        value = &state[record]["fields"][name];
        if value.is_null() {
            return Err(format!("{record}: spec gives {name} no value").into());
        }
        record = value["name"].as_str().unwrap_or_default();
    }
    Ok(value)
}

fn items(value: &Value) -> Result<&Vec<Value>> {
    Ok(value["items"].as_array().ok_or("expected a list")?)
}

/// A value as the writer shows it.
fn text(value: &Value) -> Result<String> {
    let part = match value["kind"].as_str() {
        Some("absent") => return Ok(String::new()),
        Some("duration") => return Ok(format!("{}ms", value["ms"])),
        Some("member") => &value["name"],
        Some("text" | "nat" | "bool") => &value["value"],
        _ => return Err(format!("a value without a text: {value}").into()),
    };
    Ok(part.as_str().map_or(part.to_string(), String::from))
}

fn fill(state: &Value, record: &str, pattern: &str) -> Result<String> {
    let mut out = String::new();
    let mut rest = pattern;
    while let Some((before, after)) = rest.split_once('{') {
        let (path, tail) = after.split_once('}').ok_or("a path without an end")?;
        out += before;
        out += &match path.strip_prefix('#') {
            Some(list) => items(field(state, record, list)?)?.len().to_string(),
            None => text(field(state, record, path)?)?,
        };
        rest = tail;
    }
    Ok(out + rest)
}

/// The texts of the board, from Spec's model and state alone.
fn board(model: &Value, state: &Value) -> Result<Texts> {
    let records = |kind: &str| -> Vec<&str> {
        let all = model["instances"].as_array().into_iter().flatten();
        all.filter(|i| i["type"] == kind)
            .filter_map(|i| i["name"].as_str())
            .collect()
    };
    let (gaps, milestones) = (records("gov::Gap"), records("gov::Milestone"));
    let totals = format!("Gaps: {}, milestones: {}", gaps.len(), milestones.len());
    let mut out = Texts::from([("board.totals".into(), totals)]);
    for (kind, id, shown) in BOARD {
        for record in records(kind) {
            out.insert(fill(state, record, id)?, fill(state, record, shown)?);
        }
    }
    for milestone in milestones {
        let list = fill(state, milestone, "board.{id}.milestone.needed")?;
        let needs = items(field(state, milestone, "needs")?)?;
        for gap in needs {
            let gap = gap["name"].as_str().ok_or("expected a reference")?;
            let id = fill(state, gap, "{id}.gap")?;
            out.insert(format!("{list}.{id}"), fill(state, gap, "{title}")?);
        }
        if needs.is_empty() {
            out.insert(list, String::new());
        }
    }
    Ok(out)
}

/// The text of each element in a page's main element that holds no other.
fn shown(page: &str) -> Texts {
    let main = page.split_once("<main").map_or("", |(_, rest)| rest);
    let main = main.split("</main>").next().unwrap_or_default();
    let texts = main.split(" id=\"").skip(1).filter_map(|rest| {
        let (id, rest) = rest.split_once('"')?;
        let (text, rest) = rest.split_once('>')?.1.split_once('<')?;
        rest.starts_with('/').then(|| (id.into(), text.into()))
    });
    texts.collect()
}

fn compare(page: &Texts, spec: &Texts) -> Result<()> {
    for id in page.keys().chain(spec.keys()) {
        let (page, spec) = (page.get(id), spec.get(id));
        if page != spec {
            return Err(format!("{id}: the page shows {page:?}, spec gives {spec:?}").into());
        }
    }
    Ok(())
}

impl Build {
    fn print(&self, args: &[&str]) -> Result<Value> {
        let mut cmd = self.command(&self.root);
        let out = cmd.args(args).args(UNITS).output()?;
        if !out.status.success() {
            let why = String::from_utf8_lossy(&out.stderr);
            return Err(format!("{cmd:?}: {}\n{why}", out.status).into());
        }
        Ok(serde_json::from_slice(&out.stdout)?)
    }

    pub fn values(&self) -> Result<()> {
        let dir = self.fresh(OUT.as_ref(), &["values.spec", "out"])?;
        let writer = self.root.join("build/writers/release/spec-ui");
        let sources = UNITS.map(|unit| format!("../../../{unit}"));
        let manifest = include_str!("../fixtures/page.spec.in")
            .replace("@name@", "values")
            .replace("@sources@", &serde_json::to_string(&sources)?)
            .replace("@writer@", &serde_json::to_string(&writer)?)
            .replace("@options@", "");
        let path = dir.join("values.spec");
        File::create_new(&path)?.write_all(manifest.as_bytes())?;
        run(self
            .command(&self.root)
            .arg("build")
            .arg(&path)
            .args(["--target", "ui-web"]))?;
        output::inspect(&dir)?;
        let page = |name: &str| -> Result<Texts> {
            Ok(shown(&fs::read_to_string(
                dir.join("out/ui-web").join(name),
            )?))
        };

        let state = self.print(&["sim", "--step", "--initial"])?;
        let mut texts = page("board.html")?;
        texts.retain(|id, _| {
            !id.starts_with("board.gaps.head.") && !id.starts_with("board.gaps.caption")
        });
        compare(&texts, &board(&self.print(&["model"])?, &state["state"])?)?;

        let check = self.print(&["check", "--json", "--phase", "build"])?;
        let digest = check["digest"].as_str().ok_or("spec check: no digest")?;
        let spec = Texts::from([
            (
                "stamp.title".into(),
                fill(&state["state"], "notes::first", "{title}")?,
            ),
            (
                "stamp.digest".into(),
                format!("Built from the model {digest}"),
            ),
        ]);
        compare(&page("stamp.html")?, &spec)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn a_page_differs_from_the_state_by_a_value_or_an_element() {
        let model = json!({"instances": [
            {"name": "gov::later", "type": "gov::Milestone"},
            {"name": "gov::loops", "type": "gov::Gap"},
        ]});
        let text = |t: &str| json!({"kind": "text", "value": t});
        let gap = json!({"kind": "ref", "name": "gov::loops"});
        let mut state = json!({
            "gov::later": {"fields": {
                "id": text("later"),
                "title": text("Later"),
                "needs": {"kind": "list", "items": [gap]},
                "tasks": {"kind": "nat", "value": 3},
                "window": {"kind": "duration", "ms": 5},
                "share": {"kind": "member", "name": "0.5"},
                "fixed": {"kind": "bool", "value": true},
            }},
            "gov::loops": {"fields": {
                "id": text("loops"),
                "title": text("Loops"),
                "status": {"kind": "member", "name": "Open"},
                "owner": {"kind": "ref", "name": "gov::language"},
                "needs": {"kind": "list", "items": []},
                "note": {"kind": "absent"},
            }},
            "gov::language": {"fields": {"name": text("Language")}},
        });
        let page = r#"<main id="board"><p id="board.totals">Gaps: 1, milestones: 1</p>
            <p id="board.later.milestone.name">Later</p>
            <p id="board.later.milestone.needs">Gaps needed: 1</p>
            <p id="board.later.milestone.plan">3 tasks in 5ms, share 0.5, fixed: true</p>
            <li id="board.later.milestone.needed.loops.gap">Loops</li>
            <tr id="board.gaps.loops.gap"><td id="board.gaps.loops.gap.title">Loops</td>
            <td id="board.gaps.loops.gap.status">Open</td>
            <td id="board.gaps.loops.gap.owner">Language</td>
            <td id="board.gaps.loops.gap.needs">0</td>
            <td id="board.gaps.loops.gap.note"></td></tr></main>
            <script id="ui-live">{}</script>"#;
        let spec = board(&model, &state).unwrap();
        compare(&shown(page), &spec).unwrap();
        for (from, to, id) in [
            ("3 tasks", "4 tasks", "board.later.milestone.plan"),
            (">Open<", "><", "board.gaps.loops.gap.status"),
            ("gap.owner", "gap.other", "board.gaps.loops.gap.other"),
        ] {
            let error = compare(&shown(&page.replace(from, to)), &spec).unwrap_err();
            assert!(error.to_string().starts_with(id), "{error}");
        }
        let list = json!({"kind": "list", "items": []});
        state["gov::later"]["fields"]["needs"] = list;
        let spec = board(&model, &state).unwrap();
        let empty = page.replace("needed: 1", "needed: 0").replace(
            r#"<li id="board.later.milestone.needed.loops.gap">Loops</li>"#,
            r#"<ul id="board.later.milestone.needed"></ul>"#,
        );
        compare(&shown(&empty), &spec).unwrap();
        let error = compare(&shown(page), &spec).unwrap_err().to_string();
        assert!(error.starts_with("board.later.milestone.need"), "{error}");
        state["gov::language"]["fields"]["name"] = Value::Null;
        let error = board(&model, &state).unwrap_err().to_string();
        assert_eq!(error, "gov::language: spec gives name no value");
    }
}
