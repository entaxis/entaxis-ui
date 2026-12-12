/// Interactive web. Entaxis renders the initial page and publishes the transition policy the
/// browser consults. The isolated lending host remains the only writer of loan state.
package entaxis-ui-interactive;
layer world;
use entaxis-ui, entaxis-ui-engine, entaxis-ui-library, html;

/// Client state for a keyed borrowing control.
domain borrowing-control;

/// Browser actions by phase. A request can be sent only in the available phase.
struct Controls {
    submit: Bool,
    refresh: Bool,
    notice: String,
}

/// A status and its available actions. Unknown outcomes can only be refreshed.
fn library_controls() -> Map<String, Controls> {
    {
        available: {submit: true, refresh: true, notice: ""},
        pending: {submit: false, refresh: false, notice: "Requesting the book…"},
        unknown: {submit: false, refresh: true, notice: "Refresh to check the current status."},
        unavailable: {submit: false, refresh: true, notice: ""},
    }
}

/// A request belongs to a single view generation and one book. A transport failure retains the key
/// for a read-only receipt check. A replacement gets a fresh generation.
#[domain(borrowing-control)]
system BorrowSession {
    state {
        phase: String = "available";
        request: String = "";
        generation: Int = 0;
        draft: String = "";
    }

    invariant state.phase != "pending" || state.request != "";
    invariant !library_controls()[state.phase].submit || state.request == "";

    /// A note lives only in the current view.
    operation note(text: String) {
        update {
            draft: text,
        }
    }

    /// The invocation captures the request identity before dispatch.
    operation press(generation: Int, book: String, request: String) {
        require generation == state.generation else disposed;
        require book == "state" && library_request(request) else invalid-binding;
        require library_controls()[state.phase].submit else disabled;
        update {
            phase: "pending",
            request: request,
        }
    }

    /// A timeout is not a rejection. Leave the key for reconciliation.
    operation lost(generation: Int, request: String) {
        require generation == state.generation && request == state.request else obsolete;
        require state.phase == "pending" else idle;
        update {
            phase: "unknown",
        }
    }

    /// Both the response and a refresh project a current offer. No loan is made here.
    operation receive(generation: Int, request: String, free: Bool) {
        require generation == state.generation && request == state.request else obsolete;
        update {
            phase: if free { "available" } else { "unavailable" },
            request: "",
        }
    }

    /// Dispose local state. A pending domain operation stays in the reconciliation queue.
    operation replace() {
        update {
            generation: state.generation + 1,
            phase: "unknown",
            draft: "",
        }
    }

    /// I01. The second activation sees the outstanding request.
    scenario double-activation {
        step press(generation: 0, book: "state", request: "one");
        step press(generation: 0, book: "state", request: "two") refused(disabled);
        expect {
            state.phase == "pending" && state.request == "one";
        }
    }

    /// A losing view keeps its local draft through timeout and reconciliation.
    scenario reconcile {
        step note(text: "Read later");
        step press(generation: 0, book: "state", request: "one");
        step lost(generation: 0, request: "other") refused(obsolete);
        step lost(generation: 0, request: "one");
        step press(generation: 0, book: "state", request: "two") refused(disabled);
        step lost(generation: 0, request: "one") refused(idle);
        step receive(generation: 0, request: "one", free: false);
        expect {
            state.phase == "unavailable" && state.request == "" && state.draft == "Read later";
        }
    }

    /// A late reply cannot mutate a new instance at the same path.
    scenario replace-while-pending {
        step note(text: "Local");
        step press(generation: 0, book: "wrong", request: "one") refused(invalid-binding);
        step press(generation: 0, book: "state", request: "one");
        step replace() expect { state.phase == "unknown"; };
        step receive(generation: 0, request: "one", free: true) refused(obsolete);
        step press(generation: 0, book: "state", request: "two") refused(disposed);
        step receive(generation: 1, request: "one", free: true);
        expect {
            state.phase == "available" && state.request == "" && state.draft == ""
                && state.generation == 1;
        }
    }

    /// No state with an unresolved request accepts another submission.
    property single-flight {
        formula: "AG invariants";
    }

    explore {
        depth: 4;
        constraint: [state.generation <= 2];
        inputs: {
            note: {text: ["draft"]},
            press: [
                {generation: 0, request: "one", book: "state"},
                {generation: 0, request: "two", book: "state"},
                {generation: 0, request: "", book: "other"},
            ],
            lost: {generation: [0], request: ["one", "two"]},
            receive: {generation: [0, 1], request: ["", "one", "two"], free: [false, true]},
        };
    }
}
