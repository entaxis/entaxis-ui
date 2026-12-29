systems 2

/// Compose consumer JSX with the kit and application theme before selecting the renderer.
package entaxis-ui-publication;
use entaxis-ui-author, entaxis-ui-kit;

/// A title, portable projection and validated appearance for publication.
struct Document {
    title: String,
    theme: entaxis-ui-kit::KitTheme,
    view: entaxis-ui-author::JsxResult,
}

/// Applications supply their components, theme and public data separately.
fn ui_document(title: String, theme: entaxis-ui-kit::KitTheme,
    components: List<entaxis-ui-author::JsxDeclaration>, entry: String, data: Any) -> Document {
    let source = kit_components() + components;
    let profile = {layouts: [], hosts: [], includes: {}};
    {title: title, theme: theme, view: jsx_project(source, entry, data, profile)}
}
