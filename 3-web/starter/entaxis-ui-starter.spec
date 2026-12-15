/// The default production starts with app/Index and an optional project theme.
package entaxis-ui-starter;
layer world;
use app, app-theme, entaxis-ui, entaxis-ui-author, entaxis-ui-publication, entaxis-ui-document,
    entaxis-ui-kit-web, entaxis-ui-styles;

/// Static documents from a project.
domain pages;

/// Compile one portable root to HTML and a theme stylesheet.
#[domain(pages)]
system Site {
    state {
        files: Map<String, String> = {};
        trees: Map<String, entaxis-ui::PageNode> = {};
        definitions: Map<String, Map<String, String>> = {};
    }

    operation build() {
        let components = jsx_components("app");
        let d = ui_document("Index", page_theme(), components, "Index", {});
        let style = kit_css(d.theme);
        let heading = find(
            page_walk(d.view.root).nodes,
            |n| n.kind == "Text" && default(n.role, "") == "heading",
        );
        let title = trim(default(default(heading, {}).text, ""));
        require contains(pluck(components, "name"), "Index") else missing-index;
        require d.view.code == "" && valid_page(d.view.root, [], []) else invalid-view;
        require document_supported(d.view.root) else unsupported-page;
        require style.code == "" else invalid-theme;
        update {
            trees: {"index.html": d.view.root},
            definitions: {"index.html": d.view.definitions},
            files: {
                "index.html": DocumentPage(if title == "" { d.title } else { title }, d.view.root),
                "theme.css": style.css + document_layout(),
            },
        }
    }

    scenario publish {
        step build();
        expect {
            contains(default(state.files["index.html"], ""), "<main>");
            len(default(state.files["theme.css"], "")) > 0;
            len(state.trees) == 1;
        }
    }
}
