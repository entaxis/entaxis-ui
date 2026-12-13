/// A profile editor backed by the profile-edit contract.
package entaxis-ui-form-site;
use entaxis-ui, entaxis-ui-jsx, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-kit-web,
    entaxis-ui-document, entaxis-ui-form, html;

/// Profile editing over a capability supplied by the host.
domain profile-page;

/// The publication contains public labels only. The API owns each session snapshot.
#[domain(profile-page)]
system Site {
    state {
        files: Map<String, String> = {};
        trees: Map<String, entaxis-ui::PageNode> = {};
    }

    operation build() {
        let initial = form_snapshot(false, "", 0, false);
        let page = jsx_project(
            kit_components() + [decl("component:entaxis-ui-form-site/FormPage")],
            "FormPage",
            {description: initial.message},
            {layouts: [], hosts: ["profile-editor"], includes: {}},
        );
        let style = kit_css(kit_theme());
        require page.code == "" && style.code == "" else invalid-form;
        require count(page.root.children, |child| child.kind == "Slot") == 1
                    && all(
                        page.root.children,
                        |child| child.kind == "Slot" || document_supported(child),
                    ) else invalid-profile;
        update {
            files: {
                "index.html": ProfileDocument(page.root),
                "theme.css": style.css + document_layout()
                    + "input,button{box-sizing:border-box;font:inherit;max-width:100%;padding:.\
                        55rem}button:disabled{opacity:.6}",
            },
            trees: {"index.html": page.root},
        }
    }

    scenario publish {
        step build();
        expect {
            contains(state.files["index.html"], "profile");
            contains(state.files["index.html"], "disabled");
            !contains(state.files["index.html"], "Ada");
        }
    }
}

/// The static page always starts with an empty, disabled editor.
component FormPage(description: String) {
    <Column id="profile">
      <Heading id="title">Profile handle</Heading>
      <Paragraph id="hint">Start with a letter. Use 2 to 32 letters, digits, underscores or hyphens.</Paragraph>
      <Host id="editor" name="profile-editor" label="Handle" text={description} />
    </Column>
}

/// Native HTML controls for the profile editor slot.
component Editor(n: entaxis-ui::PageNode) {
    <form id={n.id} class="Column kit-card" aria-labelledby="title">
      <label for="handle">{n.label}</label>
      <input id="handle" type="text" aria-describedby="hint message" required="true" disabled="true" />
      <div class="Row">
        <button id="submit" class="kit-link" type="submit" disabled="true">Submit</button>
        <button id="refresh" type="button" disabled="true">Refresh</button>
      </div>
      <p role="status" id="message">{n.text}</p>
    </form>
}

/// Use the document renderer for all ordinary content.
component ProfileDocument(root: entaxis-ui::PageNode) {
    <doctype />
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>Profile handle</title>
        <link rel="stylesheet" href="theme.css" />
        <script src="editor.js" defer="true" />
      </head>
      <body>
        <main class="Column" id={root.id}>
          <Each of={root.children} as="child">
            <If test={child.kind == "Slot"}>
              <Editor n={child} />
              <Else>
                <DocumentNode n={child} />
              </Else>
            </If>
          </Each>
        </main>
      </body>
    </html>
}

/// Load the local bridge only after the markup is available.
element script {
    attributes: {src: "url", defer: "bool"};
}
