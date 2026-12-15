/// Opt in to publishing the documentation's own sources under Try it. Build this package
/// separately. The application cannot import the Studio host.
package entaxis-ui-try;
layer world;
use entaxis-ui-site, entaxis-ui-sandbox;

/// Only publish an approved set of checked packages.
domain documentation;

/// Public inputs reviewed for this site. A new dependency requires an explicit decision.
fn public_packages() -> List<String> {
    [
        "app",
        "app-theme",
        "entaxis-ui",
        "entaxis-ui-author",
        "entaxis-ui-climb",
        "entaxis-ui-code-web",
        "entaxis-ui-document",
        "entaxis-ui-engine",
        "entaxis-ui-fitting",
        "entaxis-ui-gallery",
        "entaxis-ui-jsx",
        "entaxis-ui-kit",
        "entaxis-ui-kit-web",
        "entaxis-ui-landing",
        "entaxis-ui-samples",
        "entaxis-ui-site",
        "entaxis-ui-styles",
        "html",
        "information",
        "logic",
    ]
}

/// Build next to the ordinary publication, sharing its interpreter, assets and theme.
#[domain(documentation)]
system Studio {
    state {
        files: Map<String, String> = {};
    }

    operation build(allowed: List<String>) {
        let output = sandbox_files("entaxis-ui-site/Site", "publish", allowed);
        require len(keys(output)) == 2 else unreviewed;
        update {
            files: output,
        }
    }

    scenario publish {
        step build(allowed: public_packages());
        expect {
            contains(state.files["try.html"], "id=\"sandbox\"");
            contains(state.files["try.html"], "href=\"reference.html#runner-stateful\"");
            !contains(state.files["try.html"], "src=\"project.js\"");
            contains(state.files["session.json"], "entaxis-ui-site.spec");
            !contains(state.files["session.json"], "package entaxis-ui-try;");
        }
    }

    scenario incomplete {
        step build(allowed: []) refused(unreviewed);
        expect {
            state.files == {};
        }
    }

    scenario unrelated {
        step build(allowed: public_packages() + ["entaxis-ui-runner"]) refused(unreviewed);
        expect {
            state.files == {};
        }
    }
}
