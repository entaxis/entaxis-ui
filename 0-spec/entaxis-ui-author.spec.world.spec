// entaxis-ui-author.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-author;
use entaxis-ui, entaxis-ui-jsx;

/// Resolve local declarations using the host's package index. No source scanning or registry.
fn jsx_components(package_name: String) -> List<JsxDeclaration> {
    let members = default(default(decl("package:" + package_name), {}).members, []);
    map(filter(members, |m| m.kind == "component"), |m| decl("component:" + m.qualified))
}
