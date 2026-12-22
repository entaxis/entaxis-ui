//! Programs run in the page (records/run-host-design.md §2, §4, §5): each
//! `ui::ProgramRun` a page names, through a Program scope, a run action or a
//! base of one of its uses, read into the entry of the live program's
//! `runs` the runtime starts it from, and the bytes of its program, which the
//! writer answers beside the pages at the resource's path.
//!
//! A run's entry, as JSON: `{"name", "form": "compiled" | "interpreted",
//! "program": {"path", "digest": "sha256:<hex>"}, "grant", "args", "env",
//! "stdin", "routes": {listener: [route]}, "listeners": [name],
//! "autostart", "keep", "stopGrace"}`. `grant` is entaxis-host's grant JSON
//! (its README), which the runtime passes as the page's `requirement` too
//! (HOST-3); `routes` is the binding list of spec docs/routes.md §7.2 per
//! listener, `[]` for one of table Empty and the build's table for one of
//! table Served (HOST-10).
//!
//! Refused by name: a program that is no file of the site, whose bytes the
//! request lacks or are not its form's (a WebAssembly module of version 1;
//! a cir/1 document, one JSON object whose first key is `format` with the
//! value `cir/1`, CIR-2), a Host program (adr-0028's secrets are mounted
//! files, and a page run receives none), a grant of record collections,
//! which no page host provides (HOST-4), and a listener that serves the
//! build's table in a build without one.

use std::collections::BTreeMap;

use serde_json::{Map, Value as Json, json};
use sha2::{Digest, Sha256};
use spec_model::Value;
use spec_protocol::BinaryFile;
use spec_protocol::routes::RouteTable;

use crate::Refusal;
use crate::compile::local_file;
use crate::model::{Ir, Obj};

/// How the host runs a program (`ui::ProgramForm`).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Form {
    Compiled,
    Interpreted,
}

/// A program run of the model, read and checked.
#[derive(Clone, Debug)]
pub(crate) struct Run {
    /// The run's own name (`ProgramRun.name`).
    pub(crate) name: String,
    pub(crate) form: Form,
    /// The program's path in the site, the resource's path.
    pub(crate) path: String,
    pub(crate) bytes: Vec<u8>,
    /// Its listeners, by name.
    pub(crate) listeners: Vec<String>,
    /// The entry of the live program's `runs`.
    pub(crate) json: Json,
}

/// The program runs a model's pages name, by instance.
#[derive(Clone, Debug, Default)]
pub(crate) struct Runs {
    pub(crate) by_instance: BTreeMap<String, Run>,
}

/// `sha256:<hex>` of `bytes`.
pub(crate) fn digest(bytes: &[u8]) -> String {
    let hex: String = Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    format!("sha256:{hex}")
}

/// The program runs the model's Program scopes, run actions and bases name,
/// each read from its instance with the bytes of its program from
/// `resources` and the build's route table `routes` for a listener that
/// serves it.
pub(crate) fn runs(
    ir: &Ir,
    resources: &[BinaryFile],
    routes: Option<&RouteTable>,
) -> Result<Runs, Refusal> {
    let mut named = Vec::new();
    for s in ir.of_type("ui::ProgramScope") {
        named.push(s.req_reference("run")?);
    }
    for a in ir.of_type("ui::Action") {
        if let Some(r) = a.reference("run")? {
            named.push(r);
        }
    }
    for b in ir.of_type("ui::ApiBase") {
        named.push(b.req_reference("run")?);
    }
    let mut out = Runs::default();
    let mut names: BTreeMap<String, String> = BTreeMap::new();
    for instance in named {
        if out.by_instance.contains_key(instance) {
            continue;
        }
        let r = ir.obj(instance, "ui::ProgramRun")?;
        let run = read(ir, &r, resources, routes)?;
        if let Some(other) = names.insert(run.name.clone(), instance.to_string()) {
            return Err(r.invalid(format!(
                "the run `{}` has the name of the run `{other}`: a page tells its runs by name",
                run.name
            )));
        }
        out.by_instance.insert(instance.to_string(), run);
    }
    Ok(out)
}

fn read(
    ir: &Ir,
    r: &Obj,
    resources: &[BinaryFile],
    routes: Option<&RouteTable>,
) -> Result<Run, Refusal> {
    let name = r.req_text("name")?;
    let lower = |c: char| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-';
    if !name.starts_with(|c: char| c.is_ascii_lowercase()) || !name.chars().all(lower) {
        return Err(r.invalid(format!(
            "the run's name `{name}` is no lower-case name: [a-z][a-z0-9-]*"
        )));
    }
    let what = format!("the run `{name}`");
    let form = match r.req_member("form")? {
        "Compiled" => Form::Compiled,
        "Interpreted" => Form::Interpreted,
        other => return Err(r.invalid(format!("{what}: the form {other}"))),
    };
    let (path, bytes) = program(ir, r, &what, form, resources)?;
    let grant = ir.obj(r.req_reference("grant")?, "ui::RunGrant")?;
    let (grant_json, granted) = grant_of(&grant, &what)?;
    let env = env_of(r, &what)?;
    let names: Vec<&str> = grant.texts("envNames")?;
    for k in env.keys() {
        if !names.contains(&k.as_str()) {
            return Err(r.invalid(format!(
                "{what} gives the environment variable `{k}`, which its grant does not name \
                 (envNames)"
            )));
        }
    }
    let args = r.texts("args")?;
    if !args.is_empty() && grant.bool("process")? != Some(true) {
        return Err(r.invalid(format!(
            "{what} gives arguments, which its grant does not grant (process)"
        )));
    }
    let mut listeners = Vec::new();
    let mut tables = Map::new();
    for l in r.references("listeners")? {
        let l = ir.obj(l, "ui::RunListener")?;
        let listener = l.req_text("name")?;
        if !granted.contains(&listener) {
            return Err(l.invalid(format!(
                "{what} declares the listener `{listener}`, which its grant does not name"
            )));
        }
        let table = match l.member("table")?.unwrap_or("Empty") {
            "Served" => match routes {
                Some(t) => serde_json::to_value(&t.routes).expect("routes serialize"),
                None => {
                    return Err(l.invalid(format!(
                        "{what}: the listener `{listener}` serves the route table of the build \
                         the page calls, and this build has none: its Build names the served \
                         build in routesOf (records/console-design.md D160)"
                    )));
                }
            },
            _ => json!([]),
        };
        if tables.insert(listener.to_string(), table).is_some() {
            return Err(l.invalid(format!("{what} declares the listener `{listener}` twice")));
        }
        listeners.push(listener.to_string());
    }
    if let Some(missing) = granted.iter().find(|g| !listeners.iter().any(|l| l == *g)) {
        return Err(r.invalid(format!(
            "{what} is granted the listener `{missing}`, which it does not declare"
        )));
    }
    let keep = r.nat("keep")?.unwrap_or(1000);
    if keep == 0 {
        return Err(r.invalid(format!("{what} keeps no line of its output (keep = 0)")));
    }
    let grace = r.duration("stopGrace")?.unwrap_or(10_000);
    if grace == 0 {
        return Err(r.invalid(format!("{what} gives Stop no grace (stopGrace = 0ms)")));
    }
    let json = json!({
        "name": name,
        "form": match form { Form::Compiled => "compiled", Form::Interpreted => "interpreted" },
        "program": {"path": path, "digest": digest(&bytes)},
        "grant": grant_json,
        "args": args,
        "env": env,
        "stdin": r.text("stdin")?.unwrap_or(""),
        "routes": tables,
        "listeners": listeners,
        "autostart": r.bool("autostart")?.unwrap_or(true),
        "keep": keep,
        "stopGrace": grace,
    });
    Ok(Run {
        name: name.to_string(),
        form,
        path,
        bytes,
        listeners,
        json,
    })
}

/// The program's path in the site and its bytes, held to the run's form.
fn program(
    ir: &Ir,
    r: &Obj,
    what: &str,
    form: Form,
    resources: &[BinaryFile],
) -> Result<(String, Vec<u8>), Refusal> {
    let resource = r.req_reference("program")?;
    let res = ir.obj(resource, "std::core::Resource")?;
    // Stands for a rule of `ui::ProgramRun`: Spec 0.3 names no member of
    // std::core::Placement in a rule (gap
    // spec-rule-names-no-member-of-a-standard-enum).
    if res.member("placement")?.unwrap_or("Product") != "Product" {
        return Err(r.invalid(format!(
            "{what}: its program `{resource}` is a resource of placement Host, a file of the \
             machine the system runs on, which is how a secret is bound (adr-0028): a page run \
             receives none, and its program is a Product resource the site ships"
        )));
    }
    let path = res
        .text("path")?
        .ok_or_else(|| r.invalid(format!("{what}: its program `{resource}` names no path")))?;
    if !local_file(path) {
        return Err(r.invalid(format!(
            "{what}: its program `{resource}` has the path `{path}`, which is no file of the \
             site: page-safe segments joined by `/`, the last a file name with its extension"
        )));
    }
    let Some(file) = resources.iter().find(|f| f.path == path) else {
        return Err(r.invalid(format!(
            "{what}: its program `{resource}` (`{path}`) has no bytes in the writer's request: \
             spec-plugin/3 carries the files of every Product resource of the unit \
             (WriterRequest.resources)"
        )));
    };
    let bytes = file.bytes.clone();
    match form {
        Form::Compiled if !bytes.starts_with(b"\0asm\x01\0\0\0") => Err(r.invalid(format!(
            "{what}: its program `{path}` is no WebAssembly module of version 1, which the form \
             Compiled runs"
        ))),
        Form::Interpreted if !cir_document(&bytes) => Err(r.invalid(format!(
            "{what}: its program `{path}` is no cir/1 document, one JSON object whose first key \
             is `format` with the value `cir/1` (cir docs/cir.md §0.1), which the form \
             Interpreted runs"
        ))),
        _ => Ok((path.to_string(), bytes)),
    }
}

/// Whether `bytes` are a cir/1 document by its form (CIR-2): one JSON object
/// whose first key is `format`, its value `cir/1`. Its validity is cir's.
pub(crate) fn cir_document(bytes: &[u8]) -> bool {
    let Ok(text) = std::str::from_utf8(bytes) else {
        return false;
    };
    if serde_json::from_str::<Map<String, Json>>(text).is_err() {
        return false;
    }
    let rest = text.trim_start();
    let Some(rest) = rest.strip_prefix('{') else {
        return false;
    };
    let Some(rest) = rest.trim_start().strip_prefix("\"format\"") else {
        return false;
    };
    let Some(rest) = rest.trim_start().strip_prefix(':') else {
        return false;
    };
    rest.trim_start().starts_with("\"cir/1\"")
}

/// The grant as entaxis-host's grant JSON, and the listeners it grants.
fn grant_of<'m>(g: &Obj<'m, '_>, what: &str) -> Result<(Json, Vec<&'m str>), Refusal> {
    let mut out = Map::new();
    if g.bool("stdio")?.unwrap_or(true) {
        out.insert("stdio".into(), json!({}));
    }
    let names = g.texts("envNames")?;
    if g.bool("process")?.unwrap_or(false) {
        out.insert("process".into(), json!({ "envNames": names }));
    } else if !names.is_empty() {
        return Err(g.invalid(format!(
            "{what}: its grant names environment variables and grants no process"
        )));
    }
    if g.bool("clock")?.unwrap_or(false) {
        out.insert("clock".into(), json!({}));
    }
    if g.bool("entropy")?.unwrap_or(false) {
        out.insert("entropy".into(), json!({}));
    }
    let listeners = g.texts("listeners")?;
    if !listeners.is_empty() {
        out.insert("httpIn".into(), json!({ "listeners": listeners }));
    }
    let records = g.texts("records")?;
    if !records.is_empty() {
        return Err(g.unsupported(format!(
            "{what} is granted the record collections {}: no host in a page provides a \
             RecordStore (entaxis-host-web's first stage refuses `records`, unknown-provider; \
             records/run-host-design.md §10.2, HOST-4)",
            records.join(", ")
        )));
    }
    Ok((Json::Object(out), listeners))
}

/// The run's environment: each entry `[name, value]` of the map, both texts.
fn env_of(r: &Obj, what: &str) -> Result<BTreeMap<String, String>, Refusal> {
    let mut out = BTreeMap::new();
    let Some(value) = r.value("env") else {
        return Ok(out);
    };
    let Value::List { items } = value else {
        return Err(r.invalid(format!("{what}: its environment is no map")));
    };
    for entry in items {
        let pair = match entry {
            Value::List { items } => items.as_slice(),
            _ => &[],
        };
        let [Value::Text { value: k }, Value::Text { value: v }] = pair else {
            return Err(r.invalid(format!(
                "{what}: its environment holds an entry of no two texts: a page run receives \
                 declared texts alone, never a value of another type"
            )));
        };
        if out.insert(k.clone(), v.clone()).is_some() {
            return Err(r.invalid(format!("{what} gives the environment variable `{k}` twice")));
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_cir_document_is_an_object_whose_first_key_is_format() {
        assert!(cir_document(br#"{"format": "cir/1", "name": "m"}"#));
        assert!(cir_document(b"\n  {\n  \"format\" :\"cir/1\"}"));
        assert!(!cir_document(br#"{"name": "m", "format": "cir/1"}"#));
        assert!(!cir_document(br#"{"format": "cir/2"}"#));
        assert!(!cir_document(br#"["format", "cir/1"]"#));
        assert!(!cir_document(br#"{"format": "cir/1""#));
        assert!(!cir_document(b"\0asm"));
    }

    #[test]
    fn a_digest_is_the_sha256_of_the_bytes() {
        assert_eq!(
            digest(b""),
            "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }
}
