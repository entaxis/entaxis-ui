/// A profile editor backed by the profile-edit contract.
package entaxis-ui-form-site;
layer world;
use entaxis-ui, entaxis-ui-jsx, entaxis-ui-kit, entaxis-ui-kit-web, entaxis-ui-document,
    entaxis-ui-form, html;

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
        let doc = ui_document(
            "Profile handle",
            kit_theme(),
            [decl("component:entaxis-ui-form-site/FormPage")],
            "FormPage",
            {description: initial.message},
        );
        let style = kit_css(doc.theme);
        require doc.view.code == "" && style.code == "" else invalid-form;
        require document_supported(doc.view.root) else invalid-profile;
        update {
            files: {
                "index.html": ProfileDocument(doc.title, doc.view.root),
                "theme.css": style.css + document_layout(),
            },
            trees: {"index.html": doc.view.root},
        }
    }

    scenario publish {
        step build();
        expect {
            contains(state.files["index.html"], "disabled");
            pluck(page_walk(state.trees["index.html"]).nodes, "id")
                == [
                    "profile",
                    "title",
                    "editor",
                    "handle",
                    "actions",
                    "message",
                    "submit",
                    "refresh",
                ];
            all(page_walk(state.trees["index.html"]).nodes, |node| node.kind != "Slot");
            contains(state.files["index.html"], form_snapshot(false, "", 0, false).message);
            !contains(state.files["index.html"], "Ada");
        }
    }
}

/// The static page always starts with an empty, disabled editor.
component FormPage(description: String) {
    <Column id="profile">
      <Heading id="title">Profile handle</Heading>
      <Form id="editor" label="Profile handle">
        <TextField id="handle" label="Handle">Start with a letter. Use 2 to 32 ASCII letters, digits, underscores or hyphens.</TextField>
        <Inline id="actions">
          <SubmitButton id="submit">Submit</SubmitButton>
          <ActionButton id="refresh">Refresh</ActionButton>
        </Inline>
        <AccessNotice id="message">{description}</AccessNotice>
      </Form>
    </Column>
}

/// The page adds a local bridge to the standard document renderer.
component ProfileDocument(title: String, root: entaxis-ui::PageNode) {
    <doctype />
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>{title}</title>
        <link rel="stylesheet" href="theme.css" />
        <script src="editor.js" defer="true" />
      </head>
      <body>
        <main>
          <DocumentNode n={root} />
        </main>
      </body>
    </html>
}

/// Load the local bridge only after the markup is available.
element script {
    attributes: {src: "url", defer: "bool"};
}
