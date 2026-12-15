/// Bounded reply choices for a disposable owner's submit and independent read.
package entaxis-ui-replies;
layer world;
use boundary, boundary-http, http;

/// Evidence for an editor after the operator requests a save.
domain readback within boundary::boundary;

/// A successful submit alone never confirms an edit. Model each possible response without opening a
/// connection. A failed or outdated read keeps the result pending.
#[domain(readback)]
system Save {
    effects network;

    state {
        sent: Bool = false;
        accepted: Bool = false;
        confirmed: Bool = false;
        rejected: Bool = false;
    }

    invariant !state.confirmed || state.accepted && state.sent;
    invariant !state.rejected || !state.accepted && !state.confirmed;

    operation submit() answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {
                method: "POST",
                target: "https://example.invalid/books",
                headers: {},
                content: "new",
            },
        }
    {
        require !state.sent else already-sent;
        update {
            sent: true,
            accepted: answer.failure == "" && answer.response.status == 201,
            rejected: answer.response.status == 409 || answer.response.status == 412,
        }
    }

    operation inspect() answers { response: http::Response, failure: String }
        via boundary-http::http {
            request: {
                method: "GET",
                target: "https://example.invalid/books",
                headers: {},
                content: "",
            },
        }
    {
        require state.accepted && !state.confirmed else no-pending-change;
        update {
            confirmed: answer.failure == "" && answer.response.status == 200
                && answer.response.content == "new",
        }
    }

    scenario refreshed {
        step submit() answers { response: {status: 201, headers: {}, content: ""}, failure: "" };
        step inspect() answers {
            response: {status: 200, headers: {}, content: "old"},
            failure: "",
        } expect {
            !state.confirmed;
        };
        step inspect() answers {
            response: {status: 200, headers: {}, content: "new"},
            failure: "",
        } expect {
            state.confirmed;
        };
    }

    scenario conflict {
        step submit() answers {
            response: {status: 409, headers: {}, content: ""},
            failure: "",
        } expect {
            state.rejected;
        };
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        host: {
            submit: [
                {response: {status: 201, headers: {}, content: ""}, failure: ""},
                {response: {status: 409, headers: {}, content: ""}, failure: ""},
                {response: {status: 412, headers: {}, content: ""}, failure: ""},
                {response: {status: 0, headers: {}, content: ""}, failure: "timeout"},
            ],
            inspect: [
                {response: {status: 200, headers: {}, content: "new"}, failure: ""},
                {response: {status: 200, headers: {}, content: "old"}, failure: ""},
                {response: {status: 0, headers: {}, content: ""}, failure: "timeout"},
            ],
        };
        depth: 4;
        seed: 104729;
    }
}
