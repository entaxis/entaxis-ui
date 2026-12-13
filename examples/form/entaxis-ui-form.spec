/// One profile handle, edited by its owner and confirmed by a directory service.
package entaxis-ui-form;
layer world;

/// Editing a profile handle.
domain profiles;

/// Signed identity from the host, never a form input.
struct Principal {
    sub: String,
}

/// The host supplies its issuer's public key.
struct VerificationKey {
    kty: String,
    crv: String,
    x: String,
}

/// A validation issue safe to display next to the named field.
struct FieldIssue {
    field: String,
    code: String,
    message: String,
}

/// The only record sent to the renderer.
struct FormSnapshot {
    value: String,
    revision: Int,
    enabled: Bool,
    message: String,
}

/// The same rule drives feedback and the authoritative submit guard.
fn form_issues(value: String) -> List<FieldIssue> {
    if value == "" {
        [{field: "value", code: "required", message: "Enter a handle."}]
    } else if !matches_regex(value, "^[a-zA-Z][a-zA-Z0-9_-]{1,31}$") {
        [
            {
                field: "value",
                code: "format",
                message: "Use 2 to 32 ASCII letters, digits, underscores or hyphens. Start with \
                    a letter.",
            },
        ]
    } else {
        []
    }
}

examples form_issues {
    case("") => [{field: "value", code: "required", message: "Enter a handle."}];
    case("Ada_2") => [];
}

/// Project a trusted access decision and committed state. No pending handle or identity leaves the
/// host.
fn form_snapshot(allowed: Bool, value: String, revision: Int, pending: Bool) -> FormSnapshot {
    if !allowed {
        {value: "", revision: 0, enabled: false, message: "Sign in as the profile owner."}
    } else {
        {
            value: value,
            revision: revision,
            enabled: !pending,
            message: if pending { "Waiting for the directory." } else { "Edit your handle." },
        }
    }
}

/// Renderers read a projection and submit a candidate against its revision.
#[domain(profiles)]
#[operations(["snapshot", "submit"])]
#[signatures({
    snapshot: {returns: "FormSnapshot"},
    submit: {
        input: {value: "string", revision: "int"},
        refuses: ["forbidden", "conflict", "invalid"],
    },
})]
contract profile-edit {
    guarantee len(form_issues(state.value)) == 0;
    guarantee state.revision >= 0;
}

/// A single profile. Simulation supplies the verified claims at the caller boundary.
#[domain(profiles)]
system ProfileForm {
    params {
        /// Closed until a host supplies the issuer's public key.
        key: VerificationKey = {kty: "OKP", crv: "Ed25519", x: ""};
    }

    state {
        value: String = "Ada";
        revision: Int = 0;
        pending: String = "";
    }

    caller: token {
        alg: "EdDSA",
        key: params.key,
        issuer: "https://profiles.invalid",
        audience: "entaxis-ui-form",
        claims: Principal,
    }

    invariant state.pending == "" || len(form_issues(state.pending)) == 0;
    invariant state.pending == "" || state.revision > 0;

    /// A complete edit has two revisions, one request and one decision.
    measure resolved_edits = idiv(state.revision, 2);

    measure pending_edits = if state.pending == "" { 0 } else { 1 };

    port editing: offers profile-edit;

    /// Reload the canonical snapshot on a conflict.
    #[http({method: "GET", path: "/profile"})]
    query snapshot() -> FormSnapshot {
        form_snapshot(caller.sub == "owner", state.value, state.revision, state.pending != "")
    }

    /// The browser sends the handle and revision only. A refusal carries no profile data.
    #[http({
        method: "POST",
        path: "/profile",
        status: {ok: 202, forbidden: 403, conflict: 409, invalid: 422},
    })]
    operation submit(value: String, revision: Int) {
        require caller.sub == "owner" else forbidden;
        require revision == state.revision && state.pending == "" else conflict;
        require len(form_issues(value)) == 0 else invalid;
        update {
            pending: value,
            revision: state.revision + 1,
        }
    }

    /// Only the directory service can confirm the candidate stored for this request.
    #[http({method: "POST", path: "/decision", status: {ok: 200, forbidden: 403, stale: 409}})]
    operation resolve(revision: Int, accepted: Bool) {
        require caller.sub == "directory" else forbidden;
        require state.pending != "" && revision == state.revision else stale;
        update {
            value: if accepted { state.pending } else { state.value },
            pending: "",
            revision: state.revision + 1,
        }
    }

    /// Only the matching directory result can replace the committed handle.
    scenario save {
        step snapshot() caller {sub: "owner"} expect { result.enabled && result.revision == 0; };
        step submit(value: "Mira", revision: 0) caller {sub: "owner"};
        step snapshot() caller {sub: "owner"} expect { !result.enabled && result.value == "Ada"; };
        step resolve(revision: 1, accepted: true) caller {sub: "owner"} refused(forbidden);
        step resolve(revision: 0, accepted: true) caller {sub: "directory"} refused(stale);
        step resolve(revision: 1, accepted: true) caller {sub: "directory"};
        step resolve(revision: 1, accepted: true) caller {sub: "directory"} refused(stale);
        step snapshot() caller {sub: "owner"} expect {
            result.enabled && result.value == "Mira" && result.revision == 2;
        };
    }

    /// Refusals do not change state or disclose another user's handle or revision.
    scenario refuse {
        step submit(
            value: "Mira",
            revision: 0,
        ) caller {sub: "owner"} flaw(signature) reason(unauthenticated);
        step submit(value: "<script>", revision: 0) caller {sub: "owner"} refused(invalid);
        step submit(value: "", revision: 0) caller {sub: "owner"} refused(invalid);
        step submit(value: "Mira", revision: 0) caller {sub: "owner"};
        step submit(value: "Lee", revision: 1) caller {sub: "owner"} refused(conflict);
        step resolve(revision: 1, accepted: false) caller {sub: "directory"};
        step submit(value: "Lee", revision: 0) caller {sub: "owner"} refused(conflict);
        step submit(value: "", revision: 0) caller {sub: "guest"} refused(forbidden);
        step snapshot() caller {sub: "guest"} expect {
            !result.enabled && result.value == "" && result.revision == 0;
        };
        expect {
            state.value == "Ada" && state.pending == "" && state.revision == 2;
        }
    }

    /// A delayed approval for a rejected request cannot commit a later candidate.
    scenario retry {
        step submit(value: "Mira", revision: 0) caller {sub: "owner"};
        step resolve(revision: 1, accepted: false) caller {sub: "directory"};
        step submit(value: "Lee", revision: 2) caller {sub: "owner"};
        step resolve(revision: 1, accepted: true) caller {sub: "directory"} refused(stale);
        step snapshot() caller {sub: "owner"} expect { result.value == "Ada" && !result.enabled; };
        step resolve(revision: 3, accepted: true) caller {sub: "directory"};
        expect {
            state.value == "Lee" && state.pending == "" && state.revision == 4;
        }
    }

    property valid {
        formula: "AG invariants";
    }

    property both-outcomes {
        formula: "EF {state.value == 'Mira'} && EF {state.revision == 2 && state.value == 'Ada'}";
    }

    explore {
        depth: 4;
        inputs: {
            snapshot: [{caller: {sub: "owner"}}, {caller: {sub: "guest"}}],
            submit: [
                {caller: {sub: "owner"}, value: "Mira", revision: 0},
                {caller: {sub: "owner"}, value: "Lee", revision: 2},
                {caller: {sub: "owner"}, value: "", revision: 0},
                {caller: {sub: "guest"}, value: "Mira", revision: 0},
            ],
            resolve: [
                {caller: {sub: "owner"}, revision: 1, accepted: true},
                {caller: {sub: "directory"}, revision: 1, accepted: true},
                {caller: {sub: "directory"}, revision: 1, accepted: false},
                {caller: {sub: "directory"}, revision: 3, accepted: true},
            ],
        };
    }
}
