/// Read the build products in the same interpreter as the editor. Only the playground loads this
/// entry point. The Code component also uses code_tokens for static output.
package entaxis-ui-output;
use entaxis-ui-code-web;

/// Listing updates for the local preview.
domain listings;

/// The caller keeps the original build. Syntax tokens must reproduce both inputs exactly.
#[domain(listings)]
system Highlight {
    params {
        markup: String = "<p>Hello</p>";
        tree: String = "{\"id\":\"hello\"}";
    }

    state {
        markup: List<entaxis-ui-code-web::CodeToken> = [];
        tree: List<entaxis-ui-code-web::CodeToken> = [];
    }

    operation tokenize() {
        update {
            markup: code_tokens(params.markup, "HTML"),
            tree: code_tokens(params.tree, "JSON"),
        }
    }

    scenario listings {
        step tokenize();
        expect {
            join_with(pluck(state.markup, "text"), "") == params.markup;
            join_with(pluck(state.tree, "text"), "") == params.tree;
        }
    }
}
