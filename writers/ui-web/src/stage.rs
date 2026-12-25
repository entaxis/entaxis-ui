//! The frame of a Stage (records/console-design.md D236): a drawing that a
//! script of the project makes, which the page does not trust.
//!
//! The page holds one frame with an origin of its own (`sandbox` without
//! `allow-same-origin`) whose text stands in the attribute `srcdoc`. The
//! frame's document runs one script, the loader [`LOADER`], which its policy
//! names by its hash; the loader runs the project's script in a worker. The
//! worker has no document, no window and no WebRTC, takes over the frame's
//! policy, which lets nothing be fetched, and gets a canvas and one value,
//! known when the page is built.
//!
//! The project's script and the value stand in the frame as JSON, each `<`
//! as `\u003c`, so neither ends the element that holds it; the frame's text
//! is escaped once more for the attribute, as every attribute is
//! ([`crate::html`]).

use std::collections::BTreeMap;

use serde_json::{Value as Json, json};
use sha2::{Digest, Sha256};
use spec_model::TypeRef;
use spec_protocol::{BinaryFile, base64};

use crate::Refusal;
use crate::expr::PVal;
use crate::html::{escape, segment};
use crate::images::{Shipped, shipped};
use crate::model::Ir;
use crate::records::{self, Unread};
use crate::types;

/// The loader of a Stage's frame.
pub const LOADER: &str = include_str!("../runtime/stage.js");

/// The policy of a page that holds a Stage: no frame of it goes to an
/// address, so the frame cannot carry what it knows into one. The text of a
/// frame that stands in the page needs no source.
pub(crate) const PAGE_POLICY: &str = "frame-src 'none'";

/// The largest script of a drawing, in bytes.
const MAX_SCRIPT: usize = 1024 * 1024;

/// The largest natural number and duration a script reads as it is, 2^53 - 1.
const MAX_NATURAL: u64 = (1 << 53) - 1;

/// How deep a value of a drawing nests, and how many texts, numbers, lists
/// and records it holds. A record of the model that names itself through
/// others ends here.
const MAX_DEPTH: usize = 16;
const MAX_PARTS: usize = 100_000;

/// What a page gives its Stages: the texts of the scripts, by resource
/// instance, the page's color schemes and its language.
pub(crate) struct Ground<'a> {
    pub(crate) scripts: &'a BTreeMap<String, String>,
    pub(crate) schemes: Vec<String>,
    pub(crate) language: Option<&'a str>,
}

/// The policy of a Stage's frame: its loader and a worker of its own text,
/// nothing else. A worker made from a Blob takes it over.
pub(crate) fn policy() -> String {
    format!(
        "default-src 'none'; script-src 'sha256-{}'; worker-src blob:",
        base64::encode(&Sha256::digest(LOADER.as_bytes()))
    )
}

/// The texts of the scripts the model's drawings name, by resource instance.
pub(crate) fn scripts(
    ir: &Ir,
    resources: &[BinaryFile],
) -> Result<BTreeMap<String, String>, Refusal> {
    let mut out = BTreeMap::new();
    for drawing in ir.of_type("ui::Drawing") {
        let name = drawing.req_reference("script")?;
        if out.contains_key(name) {
            continue;
        }
        let Shipped {
            what,
            path,
            declared,
            ext,
            bytes,
        } = shipped(ir, &drawing, name, resources, "the script of a Stage")?;
        let script = match declared {
            Some(media) => matches!(media, "text/javascript" | "application/javascript"),
            None => ext == "js",
        };
        if !script {
            return Err(drawing.invalid(format!(
                "{what} (`{path}`{}) is no script: a JavaScript file (`.js`) of one classic script",
                declared.map(|d| format!(", {d}")).unwrap_or_default()
            )));
        }
        if bytes.len() > MAX_SCRIPT {
            return Err(drawing.invalid(format!(
                "{what} (`{path}`): {} bytes, above {MAX_SCRIPT}",
                bytes.len()
            )));
        }
        let text = std::str::from_utf8(bytes)
            .map_err(|_| drawing.invalid(format!("{what} (`{path}`): no UTF-8 text")))?;
        out.insert(name.to_string(), text.to_string());
    }
    Ok(out)
}

/// The text of the frame of a Stage named `label`: its policy, its canvas,
/// what the loader gives the script, and the loader. `value` is JSON
/// ([`value`]). It names the page's color schemes: a browser gives a frame of
/// another scheme than its page a white ground.
pub(crate) fn document(ground: &Ground, script: &str, value: &str, label: &str) -> String {
    let given = format!(
        "{{\"schemes\":{},\"script\":{},\"value\":{value}}}",
        json!(ground.schemes),
        json!(script)
    )
    .replace('<', "\\u003c");
    let lang = ground
        .language
        .map(|l| format!(" lang=\"{}\"", escape(l)))
        .unwrap_or_default();
    let label = escape(label);
    format!(
        "<!doctype html><html{lang}><head><meta charset=\"utf-8\"><meta \
         http-equiv=\"Content-Security-Policy\" content=\"{}\"><meta name=\"color-scheme\" \
         content=\"{}\"><title>{label}</title></head><body>\
         <canvas role=\"application\" aria-label=\"{label}\" tabindex=\"0\"></canvas><script \
         type=\"application/json\" id=\"given\">{given}</script><script>{LOADER}</script></body></html>",
        policy(),
        escape(&ground.schemes.join(" "))
    )
}

/// The value `v` as the script of a drawing reads it, in JSON: a text and a
/// member of a closed set as a text, a number as a number, a duration as its
/// milliseconds, a record by its fields, what is absent as `null`; or why it
/// is none.
pub(crate) fn value(ir: &Ir, v: &PVal) -> Result<String, String> {
    let mut out = String::new();
    let mut parts = 0;
    write(ir, v, &mut Vec::new(), &mut parts, &mut out)?;
    Ok(out)
}

fn write(
    ir: &Ir,
    v: &PVal,
    at: &mut Vec<String>,
    parts: &mut usize,
    out: &mut String,
) -> Result<(), String> {
    let place = |at: &[String]| {
        if at.is_empty() {
            "it".to_string()
        } else {
            format!("`{}`", at.join("."))
        }
    };
    *parts += 1;
    if *parts > MAX_PARTS {
        return Err(format!("it holds more than {MAX_PARTS} values"));
    }
    if at.len() > MAX_DEPTH {
        return Err(format!("{} nests deeper than {MAX_DEPTH}", place(at)));
    }
    let mut fields: Vec<(String, PVal)> = Vec::new();
    match v {
        PVal::Absent | PVal::StoredAbsent => out.push_str("null"),
        PVal::Text(s) | PVal::Member(s) => out.push_str(&json!(s).to_string()),
        PVal::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        PVal::Nat(n) | PVal::Duration(n) if *n > MAX_NATURAL => {
            return Err(format!(
                "{} is {n}, above {MAX_NATURAL}, the largest number a script reads as it is",
                place(at)
            ));
        }
        PVal::Below(n) if n.unsigned_abs() > MAX_NATURAL => {
            return Err(format!(
                "{} is {n}, below -{MAX_NATURAL}, the smallest number a script reads as it is",
                place(at)
            ));
        }
        PVal::Nat(n) | PVal::Duration(n) => out.push_str(&n.to_string()),
        PVal::Below(n) => out.push_str(&n.to_string()),
        PVal::Decimal(n) => out.push_str(&n.canonical()),
        PVal::Number(x) => out.push_str(&json!(x.value()).to_string()),
        PVal::List(items) => {
            out.push('[');
            for (i, item) in items.iter().enumerate() {
                if i > 0 {
                    out.push(',');
                }
                at.push(i.to_string());
                write(ir, item, at, parts, out)?;
                at.pop();
            }
            out.push(']');
            return Ok(());
        }
        PVal::Record(given) => fields.extend(given.iter().map(|(k, v)| (k.clone(), v.clone()))),
        PVal::Instance(name) => {
            let decl = ir
                .instance(name)
                .and_then(|i| ir.type_decl(&i.ty))
                .ok_or_else(|| format!("the model declares no type of the record `{name}`"))?;
            for f in &decl.fields {
                let read = records::field(ir, name, &f.name).map_err(|why| match why {
                    Unread::Invalid(why) | Unread::Unknown(why) | Unread::Unsupported(why) => why,
                })?;
                fields.push((f.name.clone(), read));
            }
        }
    }
    if matches!(v, PVal::Record(_) | PVal::Instance(_)) {
        out.push('{');
        for (i, (name, value)) in fields.iter().enumerate() {
            if i > 0 {
                out.push(',');
            }
            out.push_str(&json!(name).to_string());
            out.push(':');
            at.push(name.clone());
            write(ir, value, at, parts, out)?;
            at.pop();
        }
        out.push('}');
    }
    Ok(())
}

/// The keys of the entries `items` of the type `item`: a text itself, a
/// record its field that identifies it; or why they are none.
pub(crate) fn keys(ir: &Ir, items: &[PVal], item: Option<&TypeRef>) -> Result<Vec<String>, String> {
    let field = item.and_then(|ty| match ty {
        TypeRef::Named { name, .. } => ir.type_decl(name).and_then(|d| {
            d.fields
                .iter()
                .find(|f| types::declares_identity(d, &f.name))
                .map(|f| f.name.clone())
        }),
        _ => None,
    });
    let mut out: Vec<String> = Vec::new();
    for item in items {
        let key = match (item, &field) {
            (PVal::Text(key), _) => Some(key.clone()),
            (PVal::Record(fields), Some(f)) => fields.get(f).and_then(PVal::shown),
            (PVal::Instance(name), Some(f)) => records::field(ir, name, f)
                .ok()
                .as_ref()
                .and_then(PVal::shown),
            _ => None,
        };
        let key = key.ok_or(
            "an entry is a text or a record whose type declares which field identifies it, \
             `identity(self.<field>)`",
        )?;
        if out.contains(&key) {
            return Err(format!("the entry `{key}` occurs twice"));
        }
        out.push(key);
    }
    Ok(out)
}

/// The binding of a Stage for the runtime: for each key of its `entries` the
/// ID of the first element the element `within` holds for it, of the IDs
/// `ids` that the page shows from the start, in its order.
pub(crate) fn placed(binding: &Json, ids: &[String]) -> Result<Json, String> {
    let Some(within) = binding["within"].as_str() else {
        return Ok(json!({}));
    };
    if !ids.iter().any(|id| id == within) {
        return Err(format!(
            "no element of the page has the ID `{within}` (`within`), the full ID, with those of \
             the elements around it"
        ));
    }
    let mut entries = serde_json::Map::new();
    for key in binding["entries"].as_array().into_iter().flatten() {
        let key = key.as_str().expect("a key is a text");
        let own = format!("{within}.{}", segment(key));
        let below = format!("{own}.");
        let Some(id) = ids.iter().find(|id| **id == own || id.starts_with(&below)) else {
            return Err(format!(
                "the drawing offers `{key}`, and the page has no element for it in `{within}`: \
                 what a reader can choose in a drawing stands on the page as well"
            ));
        };
        entries.insert(key.to_string(), json!(id));
    }
    Ok(json!({ "entries": entries }))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_loader_stands_in_a_script_and_its_hash_in_the_policy() {
        assert!(crate::page::inline_safe(LOADER, "script"));
        assert!(!LOADER.contains('\r'));
        let policy = policy();
        assert!(policy.starts_with("default-src 'none'; script-src 'sha256-"));
        assert!(policy.ends_with("='; worker-src blob:"), "{policy}");
    }

    #[test]
    fn a_text_of_the_script_or_the_value_ends_no_element_of_the_frame() {
        let ground = Ground {
            scripts: &BTreeMap::new(),
            schemes: vec!["dark".into()],
            language: Some("en"),
        };
        let text = "</script><b>&quot;&lt;/script&gt;";
        let frame = document(&ground, text, &json!([text]).to_string(), "A \"shelf\"");
        assert_eq!(frame.matches("</script").count(), 2);
        assert!(!frame.contains("<b>"));
        let (_, given) = frame.split_once("id=\"given\">").expect("the value");
        let (given, _) = given.split_once("</script>").expect("its end");
        let given: Json = serde_json::from_str(given).expect("JSON");
        assert_eq!(
            given,
            json!({ "schemes": ["dark"], "script": text, "value": [text] })
        );
        assert!(frame.contains("aria-label=\"A &quot;shelf&quot;\""));
        assert!(frame.contains("<meta name=\"color-scheme\" content=\"dark\">"));
    }

    #[test]
    fn an_entry_goes_to_the_first_element_of_its_item() {
        let ids: Vec<String> = [
            "shelf",
            "shelf.a",
            "shelf.a.name",
            "shelf.b_20c.name",
            "shelf.b_20c.note",
        ]
        .map(String::from)
        .to_vec();
        let placed = |entries: Json, within: &str| {
            placed(&json!({ "within": within, "entries": entries }), &ids)
        };
        assert_eq!(
            placed(json!(["a", "b c"]), "shelf"),
            Ok(json!({ "entries": { "a": "shelf.a", "b c": "shelf.b_20c.name" } }))
        );
        assert!(placed(json!(["b"]), "shelf").unwrap_err().contains("`b`"));
        assert!(
            placed(json!([]), "board")
                .unwrap_err()
                .contains("the ID `board`")
        );
        assert_eq!(super::placed(&json!({}), &ids), Ok(json!({})));
    }
}
