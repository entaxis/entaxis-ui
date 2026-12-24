//! The pages of a model's records, held to what Spec says of the same unit
//! (records/page-values-design.md section 1, R4 and R5). Each value of the
//! board is the one of the state `spec sim --step --initial` prints, and each
//! value of the progress, which the unit computes and the request of the draft
//! `spec-plugin/4` carries (section 9), the one `--v2` prints. The
//! digest a page shows is the one `spec check` prints for the phase `build`,
//! in which a page is built: a digest covers the active contexts, and `spec
//! model --digest` activates none. It is so for a unit in Spec 0.1 over the
//! published protocol and for one in Spec 0.3 over the draft.
use std::collections::BTreeMap;
use std::ffi::OsStr;
use std::fs::{self, File};
use std::io::Write;
use std::path::Path;

use serde_json::Value;

use super::{Build, GOLDEN, Result, compare as same, output, pages, run};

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

/// The page over a model in Spec 0.3, with what it computes.
const COMPUTED: [&str; 4] = [
    ".model",
    "writers/fixtures/kit-03",
    "writers/fixtures/jsx/computed",
    "writers/fixtures/computed",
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

/// What the page of `gov::progress` shows, in its order: a list of the
/// progress with what each of its items shows, or itself.
const PROGRESS: [(&str, &[(&str, &str)]); 3] = [
    (
        "",
        &[
            ("progress.title", "{title}"),
            (
                "progress.plan",
                "Share {share}, every {window}, frozen: {frozen}, in {phase}",
            ),
            ("progress.figures", "{open} open, {#next} ranked"),
        ],
    ),
    ("next", &[("progress.next.{id}.gap", "{title}")]),
    (
        "rows",
        &[
            ("progress.rows.{at}.gap.title", "{gap.title}"),
            ("progress.rows.{at}.gap.owner", "{gap.owner.name}"),
            ("progress.rows.{at}.gap.status", "{gap.status}"),
            ("progress.rows.{at}.gap.weight", "{gap.weight}"),
            ("progress.rows.{at}.gap.needs", "{#gap.needs}"),
            ("progress.rows.{at}.gap.note", "{gap.note}"),
            ("progress.rows.{at}.gap.ready", "{ready}"),
        ],
    ),
];

type Texts = BTreeMap<String, String>;

/// The field at the end of `path`, or an error when the state has no value.
/// `record` is the name of an instance, a reference to one or a record.
fn field<'a>(state: &'a Value, record: &'a Value, path: &str) -> Result<&'a Value> {
    path.split('.').try_fold(record, |record, name| {
        let value = match record["fields"].as_array() {
            Some(fields) => fields
                .iter()
                .find(|f| f["field"] == name)
                .map(|f| &f["value"]),
            None => {
                let of = record.as_str().or(record["name"].as_str());
                let of = &state[of.unwrap_or_default()];
                ["fields", "params", "state", "lets"]
                    .iter()
                    .map(|part| &of[part][name])
                    .find(|value| !value.is_null())
            }
        };
        value.filter(|v| !v.is_null()).ok_or_else(|| {
            let of = record.as_str().or(record["name"].as_str());
            format!("{}: spec gives {name} no value", of.unwrap_or("a record")).into()
        })
    })
}

fn items(value: &Value) -> Result<&Vec<Value>> {
    Ok(value["items"].as_array().ok_or("expected a list")?)
}

/// A value as the writer shows it.
fn text(value: &Value) -> Result<String> {
    let part = match value["kind"].as_str() {
        Some("absent" | "null") => return Ok(String::new()),
        Some("duration") => {
            let ms = match value["seconds"].as_str() {
                Some(seconds) => (seconds.parse::<f64>()? * 1000.0).to_string(),
                None => value["ms"].to_string(),
            };
            return Ok(format!("{ms}ms"));
        }
        Some("member") => &value["name"],
        Some("text" | "nat" | "bool" | "string" | "int" | "decimal") => &value["value"],
        _ => return Err(format!("a value without a text: {value}").into()),
    };
    Ok(part.as_str().map_or(part.to_string(), String::from))
}

fn fill(state: &Value, record: &Value, pattern: &str) -> Result<String> {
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
    let records = |kind: &str| -> Vec<&Value> {
        let all = model["instances"].as_array().into_iter().flatten();
        all.filter(|i| i["type"] == kind)
            .map(|i| &i["name"])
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
            let id = fill(state, gap, "{id}.gap")?;
            out.insert(format!("{list}.{id}"), fill(state, gap, "{title}")?);
        }
        if needs.is_empty() {
            out.insert(list, String::new());
        }
    }
    Ok(out)
}

/// The texts of the progress, in the order of the page; `{at}` is the position
/// of a row.
fn progress(state: &Value) -> Result<Vec<(String, String)>> {
    let of = Value::from("gov::progress");
    let mut out = Vec::new();
    for (list, shown) in PROGRESS {
        let one = std::slice::from_ref(&of);
        let records = match list {
            "" => one,
            list => items(field(state, &of, list)?)?,
        };
        for (at, record) in records.iter().enumerate() {
            for (id, text) in shown {
                let id = fill(state, record, &id.replace("{at}", &at.to_string()))?;
                out.push((id, fill(state, record, text)?));
            }
        }
    }
    let effort = "{total} hours by {names}";
    let effort = fill(state, &"work::effort".into(), effort)?;
    out.insert(3, ("progress.effort".into(), effort));
    out.insert(4, ("progress.free".into(), "Nothing is blocked".into()));
    Ok(out)
}

/// The text of each element in a page's main element that holds no other.
fn shown<T: FromIterator<(String, String)>>(page: &str) -> T {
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

/// `text` with `to` in the one place of `from`.
fn replaced(text: &str, from: &str, to: &str) -> Result<String> {
    match text.matches(from).count() {
        1 => Ok(text.replace(from, to)),
        n => Err(format!("`{from}` stands {n} times").into()),
    }
}

/// The page of the notes shows each word of their file of data, in its order.
fn noted(page: &str, data: &str) -> Result<()> {
    let words = data
        .lines()
        .filter_map(|line| line.strip_prefix("- word: "));
    let words: Vec<_> = words
        .map(|word| word.trim_matches('"').to_owned())
        .collect();
    let mut texts: Vec<_> = shown(page);
    texts.retain(|(id, _)| id.ends_with(".word"));
    let texts: Vec<_> = texts.into_iter().map(|(_, text)| text).collect();
    if words.is_empty() || texts != words {
        return Err(format!("the page shows {texts:?}, its file of data holds {words:?}").into());
    }
    Ok(())
}

impl Build {
    fn print(&self, dir: &Path, args: &[&str], units: &[impl AsRef<OsStr>]) -> Result<Value> {
        let mut cmd = self.command(dir);
        let out = cmd.args(args).args(units).output()?;
        if !out.status.success() {
            let why = String::from_utf8_lossy(&out.stderr);
            return Err(format!("{cmd:?}: {}\n{why}", out.status).into());
        }
        Ok(serde_json::from_slice(&out.stdout)?)
    }

    pub fn values(&self) -> Result<()> {
        let dir = self.fresh(OUT.as_ref(), &["values.spec", "out", "computed", "stamp"])?;
        let writer = self.root.join("build/writers/release/spec-ui");
        let sources = UNITS.map(|unit| format!("../../../{unit}"));
        let manifest = include_str!("../fixtures/values.spec.in")
            .replace("@sources@", &serde_json::to_string(&sources)?)
            .replace("@writer@", &serde_json::to_string(&writer)?);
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

        let state = self.print(&self.root, &["sim", "--step", "--initial"], &UNITS)?;
        let mut texts = page("board.html")?;
        texts.retain(|id, _| {
            !id.starts_with("board.gaps.head.") && !id.starts_with("board.gaps.caption")
        });
        let model = self.print(&self.root, &["model"], &UNITS)?;
        compare(&texts, &board(&model, &state["state"])?)?;

        let stamp = self.stamp(&self.root, &state, &UNITS)?;
        compare(&page("stamp.html")?, &stamp)?;
        self.stamped(&dir.join("stamp"), &writer)?;
        self.computed(&dir.join("computed"), &writer)
    }

    /// The texts of the page `stamp` of `units`: the title of its note and the
    /// digest `spec check` prints. A project in `dir` is checked without paths,
    /// as it is built: paths of units in Spec 0.3 are the roots that the check
    /// judges the unit by, which is another digest.
    fn stamp(&self, dir: &Path, state: &Value, units: &[impl AsRef<OsStr>]) -> Result<Texts> {
        let check = self.print(dir, &["check", "--json", "--phase", "build"], units)?;
        let digest = check["digest"].as_str().ok_or("spec check: no digest")?;
        let title = fill(&state["state"], &"notes::first".into(), "{title}")?;
        Ok(Texts::from([
            ("stamp.title".into(), title),
            (
                "stamp.digest".into(),
                format!("Built from the model {digest}"),
            ),
        ]))
    }

    /// The page `stamp` over its unit in Spec 0.3 and the draft 4, which the
    /// project tracks beside its output.
    fn stamped(&self, dir: &Path, writer: &Path) -> Result<()> {
        let page = pages::page("stamp", &[]);
        self.project(&page, dir, writer)?;
        let manifest = dir.join(".spec");
        let draft = pages::draft(&fs::read_to_string(&manifest)?)?;
        let out = "    out: \"out\";\n";
        let tracked = format!("{out}    tracked: {{\"ui-web\": \"pages\"}};\n");
        fs::write(&manifest, replaced(&draft, out, &tracked)?)?;
        run(self.command(dir).args(["build", "--target", "ui-web"]))?;
        output::inspect(dir)?;
        let units = page.sources();
        let state = self.print(dir, &["sim", "--v2", "--step", "--initial"], &units)?;
        let page = fs::read_to_string(dir.join("out/ui-web/stamp.html"))?;
        let project: [&str; 0] = [];
        compare(&shown(&page), &self.stamp(dir, &state, &project)?)?;
        self.stale(dir)
    }

    /// `spec build --check` takes the tracked page of `dir` as it was built. It
    /// refuses the page once its file or a record of its model is another.
    fn stale(&self, dir: &Path) -> Result<()> {
        const PAGE: &str = "pages/stamp.html";
        let check = || -> Result<Option<String>> {
            let out = self.command(dir).args(["build", "--check"]).output()?;
            let printed = [out.stderr, out.stdout].concat();
            let printed = String::from_utf8_lossy(&printed).into_owned();
            Ok((!out.status.success()).then_some(printed))
        };
        if let Some(printed) = check()? {
            return Err(format!("the page as it was built is refused: {printed}").into());
        }
        for (file, from, to) in [
            (PAGE, "First note", "Another note"),
            ("jsx/stamp/model.spec", "\"First note\"", "\"Another note\""),
        ] {
            let path = dir.join(file);
            let own = fs::read_to_string(&path)?;
            fs::write(&path, replaced(&own, from, to)?)?;
            let refused = check()?;
            let differs = format!("tracked-differs: {PAGE}");
            if !refused.as_ref().is_some_and(|text| text.contains(&differs)) {
                return Err(format!("{file} is another: {refused:?} lacks {differs}").into());
            }
            fs::write(&path, own)?;
        }
        Ok(())
    }

    /// The pages of what a unit in Spec 0.3 computes and of what it reads from
    /// a file of data, over the draft 4. A request of the published protocol
    /// carries no evaluated value.
    fn computed(&self, dir: &Path, writer: &Path) -> Result<()> {
        fs::create_dir(dir)?;
        let sources = COMPUTED.map(|unit| format!("../../../../{unit}"));
        let manifest = pages::draft(&pages::site(&sources, None, writer)?)?;
        File::create_new(dir.join("site.spec"))?.write_all(manifest.as_bytes())?;
        let mut build = self.command(&self.root);
        build.arg("build").arg(dir.join("site.spec"));
        run(build.args(["--target", "ui-web"]))?;
        output::inspect(dir)?;
        let page = dir.join("out/ui-web/progress.html");
        let args = ["sim", "--v2", "--step", "--initial"];
        let state = self.print(&self.root, &args, &COMPUTED)?;
        let mut texts: Vec<_> = shown(&fs::read_to_string(&page)?);
        texts.retain(|(id, _)| {
            !id.starts_with("progress.rows.head.") && id != "progress.rows.caption"
        });
        let spec = progress(&state["state"])?;
        if let Some((page, spec)) = texts.iter().zip(&spec).find(|(a, b)| a != b) {
            return Err(format!("the page shows {page:?}, spec gives {spec:?}").into());
        }
        if texts.len() != spec.len() {
            return Err(format!("{} texts, spec gives {}", texts.len(), spec.len()).into());
        }
        let golden = self.root.join(GOLDEN).join("computed-page");
        same(&page, &golden.join("progress.html"))?;
        let page = dir.join("out/ui-web/notes.html");
        let data = self.root.join("writers/fixtures/jsx/computed/notes.yaml");
        noted(&fs::read_to_string(&page)?, &fs::read_to_string(data)?)?;
        same(&page, &golden.join("notes.html"))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn a_page_without_a_word_of_its_file_differs() {
        let page = r#"<main id="ui-root"><p id="board.notes.1.word">Tides</p>
            <p id="board.notes.2.word">Lanterns</p></main>"#;
        let data = "- word: \"Tides\"\n- word: \"Lanterns\"\n";
        noted(page, data).unwrap();
        noted(&page.replace(">Tides<", "><"), data).unwrap_err();
        noted(page, "").unwrap_err();
    }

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
