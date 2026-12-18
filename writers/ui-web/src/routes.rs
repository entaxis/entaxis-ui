//! The paths a page calls (records/console-design.md D67): any relative path
//! a `ui::HttpRoutePlan` names, held to the rules of spec `docs/routes.md`
//! (rev 2, adr-0046, "Any path") and to nothing else. ui-web assumes no
//! `api/`: the console's plan puts its service's types under
//! `api/{collection}` (`console/console.spec`), filled from the model's
//! collections, and entaxis-studio's under `_/studio`.
//!
//! - [`template`] reads a plan's path: segments joined by `/`, each a name of
//!   the characters of routes.md §3 (ASCII letters, digits and `-._~`) other
//!   than `.` and `..`, or a whole placeholder `{field}` naming a field of the
//!   use once; a path that is no such text is `invalid-route`: an absolute
//!   URL, another host (`//`), a rooted path, an empty segment, a query or a
//!   fragment, a character outside the grammar.
//! - [`held`] holds a call's path, each placeholder the value its call gives
//!   when the page is built or any segment when the value is known only at
//!   run time, to the paths routes.md §3.1 holds for something other than a
//!   route on the origin the page shares with its service: `reserved-route`
//!   for `/health`, `/livez` and `/readyz` and every path below each (so for
//!   a path whose first segment is known only at run time), `dev-route` for
//!   `/api/_dev` and every path below it, and `front-end-route` for the path
//!   of a file or a directory of the front end ui-web writes.
//!
//! The first character of a name is not held to routes.md's "beginning with
//! a letter or a digit", which a route table of a spec service obeys: the
//! paths the studio serves itself begin with `_` (`_/studio/types`), and
//! `_dev` under `api` is `dev-route`, as routes.md reports it.

use std::collections::BTreeSet;

/// A path that is no template of a relative route (routes.md §3).
pub(crate) const INVALID_ROUTE: &str = "invalid-route";

/// A path on the dev controls' paths under `/api/_dev` (routes.md §3.1).
pub(crate) const DEV_ROUTE: &str = "dev-route";

/// A path on the health paths `/health`, `/livez`, `/readyz` (routes.md
/// §3.1).
pub(crate) const RESERVED_ROUTE: &str = "reserved-route";

/// A path of a file or a directory of the front end (routes.md §3.1).
pub(crate) const FRONT_END_ROUTE: &str = "front-end-route";

/// The health paths, each held with every path below it.
const HEALTH: [&str; 3] = ["health", "livez", "readyz"];

/// One segment of a plan's path.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) enum Segment {
    /// A name, matched byte for byte.
    Name(String),
    /// A whole placeholder `{field}`: the value of a field of the use.
    Field(String),
}

/// The segments of the path `path` of a plan, or what makes it no
/// template.
pub(crate) fn template(path: &str) -> Result<Vec<Segment>, String> {
    if path.is_empty() {
        return Err("an empty path".into());
    }
    if path.contains("://") {
        return Err("an absolute URL, which names another origin".into());
    }
    if path.starts_with("//") {
        return Err("it names another host".into());
    }
    if path.starts_with('/') {
        return Err(
            "it is rooted: the page calls the paths of its routes relative, without \
             their leading `/`, from the origin that serves it (spec docs/routes.md §8.4)"
                .into(),
        );
    }
    if path.contains('?') || path.contains('#') {
        return Err(
            "a query or a fragment in the path: a GET's query parameters are its \
             route's queryParameters"
                .into(),
        );
    }
    let mut segments = Vec::new();
    let mut fields = BTreeSet::new();
    for segment in path.split('/') {
        if segment.is_empty() {
            return Err("an empty segment".into());
        }
        if let Some(field) = segment.strip_prefix('{').and_then(|s| s.strip_suffix('}')) {
            if !field_name(field) {
                return Err(format!("`{segment}` is no placeholder of a field"));
            }
            if !fields.insert(field) {
                return Err(format!("the placeholder `{segment}` twice"));
            }
            segments.push(Segment::Field(field.to_string()));
        } else if segment == "." || segment == ".." {
            return Err(format!("`{segment}` is no segment"));
        } else if !segment
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '_' | '~' | '-'))
        {
            return Err(format!(
                "`{segment}` holds a character outside ASCII letters, digits and `-._~`"
            ));
        } else {
            segments.push(Segment::Name(segment.to_string()));
        }
    }
    Ok(segments)
}

/// A placeholder's field: `^[a-zA-Z_][a-zA-Z0-9_-]*$` (http_id).
fn field_name(field: &str) -> bool {
    let mut chars = field.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-')
}

/// The paths of the front end ui-web writes: each file `rel` gives `rel`,
/// and each directory on the way the path of the directory (routes.md
/// §3.1: `admin/index.html` gives `admin` and `admin/index.html`).
#[derive(Clone, Debug, Default)]
pub(crate) struct FrontEnd {
    files: BTreeSet<String>,
    dirs: BTreeSet<String>,
}

impl FrontEnd {
    pub(crate) fn new<'f>(files: impl IntoIterator<Item = &'f str>) -> Self {
        let mut front = FrontEnd::default();
        for file in files {
            let mut at = 0;
            while let Some(slash) = file[at..].find('/') {
                front.dirs.insert(file[..at + slash].to_string());
                at += slash + 1;
            }
            front.files.insert(file.to_string());
        }
        front
    }

    /// Whether the front end holds the file `file`, such as ui-layout's
    /// wasm module when the host serves it (records/console-design.md D125).
    pub(crate) fn serves(&self, file: &str) -> bool {
        self.files.contains(file)
    }
}

/// The held path a call's path takes, as a code and the reason: `call`
/// holds each segment's name, or `None` for a value known only at run
/// time, which may be any segment; `shown` is the path as the reason names
/// it.
pub(crate) fn held(
    call: &[Option<String>],
    shown: &str,
    front: &FrontEnd,
) -> Option<(&'static str, String)> {
    let first = call.first()?;
    match first {
        None => {
            return Some((
                RESERVED_ROUTE,
                format!(
                    "the path `{shown}` begins with a segment known only at run time, so it \
                     takes /health, which is held for health probes: begin the path with a \
                     name (spec docs/routes.md §3.1)"
                ),
            ));
        }
        Some(name) if HEALTH.contains(&name.as_str()) => {
            return Some((
                RESERVED_ROUTE,
                format!(
                    "the path `{shown}` takes /{name}, which is held for health probes (spec \
                     docs/routes.md §3.1)"
                ),
            ));
        }
        Some(_) => {}
    }
    if first.as_deref() == Some("api") && call.len() >= 2 {
        match &call[1] {
            Some(name) if name == "_dev" => {
                return Some((
                    DEV_ROUTE,
                    format!(
                        "the path `{shown}` takes /api/_dev, the dev controls' path (spec \
                         docs/routes.md §3.1)"
                    ),
                ));
            }
            None => {
                return Some((
                    DEV_ROUTE,
                    format!(
                        "the path `{shown}` takes /api/_dev, the dev controls' path, by its \
                         second segment, known only at run time (spec docs/routes.md §3.1)"
                    ),
                ));
            }
            Some(_) => {}
        }
    }
    let joined = |path: &str| path.split('/').map(String::from).collect::<Vec<_>>();
    for (kind, set) in [("file", &front.files), ("directory", &front.dirs)] {
        for path in set {
            let parts = joined(path);
            if parts.len() != call.len() {
                continue;
            }
            let matches = parts
                .iter()
                .zip(call)
                .all(|(part, segment)| segment.as_ref().is_none_or(|name| name == part));
            if !matches {
                continue;
            }
            let how = if call.iter().all(Option::is_some) {
                format!("is the path of the {kind} {path}")
            } else {
                format!("matches {path}, a {kind}")
            };
            return Some((
                FRONT_END_ROUTE,
                format!(
                    "the path `{shown}` {how} of the front end ui-web writes: move the route \
                     or the page (spec docs/routes.md §3.1)"
                ),
            ));
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    fn names(path: &str) -> Vec<Option<String>> {
        path.split('/')
            .map(|s| (!s.starts_with('{')).then(|| s.to_string()))
            .collect()
    }

    #[test]
    fn a_template_is_names_and_whole_placeholders_of_the_grammar() {
        assert_eq!(
            template("_/studio/sim/{type}"),
            Ok(vec![
                Segment::Name("_".into()),
                Segment::Name("studio".into()),
                Segment::Name("sim".into()),
                Segment::Field("type".into()),
            ])
        );
        assert!(template("api/{collection}/{id}/{event}").is_ok());
        assert!(template("todos").is_ok());
        for (path, part) in [
            ("", "empty path"),
            ("https://elsewhere/x", "absolute URL"),
            ("//elsewhere/x", "another host"),
            ("/api/todos", "rooted"),
            ("api//todos", "empty segment"),
            ("api/todos/", "empty segment"),
            ("api/../x", "no segment"),
            ("./x", "no segment"),
            ("api/x?y=1", "query or a fragment"),
            ("api/x#top", "query or a fragment"),
            ("api/a b", "character outside"),
            ("api/t{id}", "character outside"),
            ("api/{a}/{a}", "twice"),
            ("api/{1a}", "no placeholder"),
        ] {
            let problem = template(path).expect_err(path);
            assert!(problem.contains(part), "{path}: {problem}");
        }
    }

    #[test]
    fn a_call_on_a_held_path_names_its_class() {
        let front = FrontEnd::new(["index.html", "_/studio.html", "app.css", "app.js"]);
        for (path, code) in [
            ("health", Some(RESERVED_ROUTE)),
            ("livez/x", Some(RESERVED_ROUTE)),
            ("readyz", Some(RESERVED_ROUTE)),
            ("{f}/x", Some(RESERVED_ROUTE)),
            ("healthy", None),
            ("api/_dev", Some(DEV_ROUTE)),
            ("api/_dev/reset", Some(DEV_ROUTE)),
            ("api/{f}", Some(DEV_ROUTE)),
            ("api/{f}/x", Some(DEV_ROUTE)),
            ("api/todos", None),
            ("api", None),
            ("app.css", Some(FRONT_END_ROUTE)),
            ("index.html", Some(FRONT_END_ROUTE)),
            ("_", Some(FRONT_END_ROUTE)),
            ("_/{f}", Some(FRONT_END_ROUTE)),
            ("_/studio.html", Some(FRONT_END_ROUTE)),
            ("_/studio/types", None),
            ("_/studio/sim/{f}", None),
            ("x/index.html", None),
        ] {
            assert_eq!(
                held(&names(path), path, &front).map(|(c, _)| c),
                code,
                "{path}"
            );
        }
    }
}
