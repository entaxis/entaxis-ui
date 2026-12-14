/// Publish a synthetic graph with Entaxis alone. Browser evidence is downstream of this package.
package ui-preview;
layer world;
use ui-book-checks;

/// Generate static files for a public local simulation.
domain publications;

/// The web build needs only Entaxis and the graph. External browser measurements belong to Screen.
#[domain(publications)]
system Preview {
    state {
        files: Map<String, String> = {};
    }

    operation build() {
        let pages = books_preview(compiled());
        require has(pages, "index.html") else refused;
        update {
            files: pages,
        }
    }

    scenario publish {
        step build();
        expect {
            sorted(keys(state.files)) == ["index.html", "simulation.js", "theme.css"];
        }
    }
}

/// A checked Core result, scoped to the synthetic Books system.
data-input compiled {
    file: "build/books/graph.json";
    type: "json";
}
