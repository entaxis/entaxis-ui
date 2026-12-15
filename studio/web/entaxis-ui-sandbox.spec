/// Build a browser-only Studio session for a deliberately published JSX project. The caller checks
/// the exact import set before serializing any source.
package entaxis-ui-sandbox;
layer world;
use entaxis-ui-runner, entaxis-ui-discovery, entaxis-ui-offline, entaxis-ui-evolve,
    entaxis-ui-author;

/// Only logical archive keys enter the public session.
struct BrowserLocation {
    file: String,
    span: entaxis-ui-author::JsxSpan,
}

/// Refer to the checked declaration in the same archive used to build the preview.
struct BrowserComponent {
    owner: String,
    name: String,
    description: String,
    params: List<String>,
    calls: List<String>,
    location: BrowserLocation?,
}

/// Keep source order and logical names identical to the CLI archive.
fn sandbox_sources(packages: List<String>) -> Map<String, String> {
    from_entries(
        flatten(
            map(
                packages,
                |name| {
                    let source = spec_source(name);
                    let parts = [source.text] + pluck(default(source.parts, []), "text");
                    map(
                        range(len(parts)),
                        |i| {key: source_file(name, i, "").key, value: parts[i]},
                    )
                },
            ),
        ),
    )
}

/// A parameterless JSX call has a null body, which to_json omits from records. Walk the original
/// declaration before serialization and retain each occurrence in both branches.
fn sandbox_calls(nodes: List<Any>) -> List<String> {
    let result = fixpoint(
        {next: nodes, names: []},
        33,
        |step| {
            let tags = map(step.next, |node| jsx_tag(node));
            {
                next: flatten(pluck(tags, "children")),
                names: step.names + filter(pluck(tags, "kind"), |kind| kind != ""),
            }
        },
    );
    result.names
}

examples sandbox_calls {
    case([{Panel: {children: [{Title: null}, {Title: null}]}}]) => ["Panel", "Title", "Title"];
}

/// Core supplies declarations during publication. Restrict the browser catalog to the application
/// world and exclude local filenames and Studio's own components.
fn sandbox_components(packages: List<String>) -> List<BrowserComponent> {
    let components = flatten(map(packages, |name| jsx_components(name)));
    let sources = jsx_sources(pluck(components, "qualified"));
    let locations = from_entries(
        map(
            sources,
            |s| [
                s.name,
                {file: source_file(first(split(s.name, "/")), s.part, "").key, span: s.span},
            ],
        ),
    );
    map(
        components,
        |c| {
            owner: first(split(c.qualified, "/")),
            name: c.name,
            description: default(decl("component:" + c.qualified).summary, ""),
            params: keys(default(c.args, {})),
            calls: sandbox_calls(c.template),
            location: default(locations[c.qualified], null),
        },
    )
}

/// A session always uses the same owner for publication and scenario replay.
fn sandbox_files(owner: String, scenario: String, allowed: List<String>) -> Map<String, String> {
    let packages = source_closure([first(split(owner, "/"))], []);
    let system = decl("system:" + owner);
    let cases = default(system.scenarios, []);
    if packages != sorted(allowed) || !contains(pluck(cases, "name"), scenario) {
        {}
    } else {
        let files = sandbox_sources(packages);
        let catalog = {
            owner: owner,
            selected: scenario,
            live: true,
            sandbox: true,
            scenarios: map(
                cases,
                |s| {
                    name: s.name,
                    summary: default(s.summary, ""),
                    steps: len(default(s.steps, [])),
                    explore: has(system, "explore"),
                },
            ),
        };
        let session = {
            files: files,
            version: sha256(to_json(files)),
            live: {system: owner, scenario: scenario},
            components: sandbox_components(packages),
            inspection: live_policies(),
            policy: spec_source("entaxis-ui-evolve").text,
        };
        if has(files, "") || any(entries(files), |e| trim(default(e.value, "")) == "") {
            {}
        } else {
            {"try.html": Runner(catalog), "session.json": to_json(session)}
        }
    }
}
