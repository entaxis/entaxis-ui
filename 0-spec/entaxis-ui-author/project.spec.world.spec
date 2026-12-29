// entaxis-ui-author/project.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// Tokenize each relevant file once, including when many sites use the same component.
fn jsx_file_sources(file: String, part: Int, text: String,
    local: List<JsxDeclaration>) -> List<JsxSource> {
    let tokens = spec_tokens(text);
    if has(tokens, "error") {
        []
    } else {
        let spans = map(
            local,
            |c| {
                name: c.qualified,
                file: file,
                part: part,
                span: jsx_component_span(tokens, c.name),
            },
        );
        filter(spans, |s| s.span != null)
    }
}

/// Match qualified declarations to Core's original package and part metadata.
fn jsx_package_sources(package_name: String, names: List<String>) -> List<JsxSource> {
    let root = default(spec_source(package_name), null);
    if root == null {
        []
    } else {
        let files = [root] + default(root.parts, []);
        let components = filter(jsx_components(package_name), |c| contains(names, c.qualified));
        flatten(
            map(
                range(len(files)),
                |part| {
                    let file = files[part];
                    let local = filter(components, |c| default(c.file, root.file) == file.file);
                    if len(local) == 0 {
                        []
                    } else {
                        jsx_file_sources(file.file, part, file.text, local)
                    }
                },
            ),
        )
    }
}

/// A checked include can assign owners only to its own nodes. Verify each qualified declaration
/// against the loaded world, including declarations outside the enclosing layout's catalog.
fn jsx_owned(result: JsxResult) -> Bool {
    if result.code != "" || result.path == "" || default(result.root, null) == null
        || default(result.definitions, null) == null {
        false
    } else {
        let walk = page_walk(result.root);
        len(walk.frontier) == 0
            && sorted(keys(result.definitions)) == sorted(pluck(walk.nodes, "id"))
            && all(
                set(values(result.definitions)),
                |name| name != "" && default(decl("component:" + name).qualified, "") == name,
            )
    }
}
