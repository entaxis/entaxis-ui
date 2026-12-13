/// Default production for an application with a document() function.
package entaxis-ui-starter;
layer world;
use app, entaxis-ui, entaxis-ui-document, entaxis-ui-kit-web;

/// Static documents from a project.
domain pages;

/// Compile one portable root to HTML and a theme stylesheet.
#[domain(pages)]
system Site {
    state {
        files: Map<String, String> = {};
        trees: Map<String, entaxis-ui::PageNode> = {};
    }

    operation build() {
        let d = document();
        let style = kit_css(d.theme);
        require d.view.code == "" && valid_page(d.view.root, [], []) else invalid-view;
        require trim(d.title) != "" && document_supported(d.view.root) else unsupported-page;
        require style.code == "" else invalid-theme;
        update {
            trees: {"index.html": d.view.root},
            files: {
                "index.html": DocumentPage(d.title, d.view.root),
                "theme.css": style.css + document_layout(),
            },
        }
    }

    scenario publish {
        step build();
        expect {
            contains(state.files["index.html"], "<main>");
            len(state.files["theme.css"]) > 0;
            len(state.trees) == 1;
        }
    }
}
