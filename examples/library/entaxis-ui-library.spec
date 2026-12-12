/// The isolated, single-copy lending host. A signed session identifies the reader.
package entaxis-ui-library;
layer world;
use entaxis-ui;

/// Borrowing one physical copy from a collection.
domain lending;

/// The only claim needed to look up membership.
struct Reader {
    sub: String,
}

/// A public Ed25519 verification key supplied at service startup.
struct VerificationKey {
    kty: String,
    crv: String,
    x: String,
}

/// A receipt is visible only to the same reader and request.
struct Receipt {
    committed: Bool,
    offer: entaxis-ui::BorrowView,
}

/// The view is constructed from public facts. The owner and the request stay at the host.
fn library_offer(allowed: Bool, mine: Bool, revision: Int) -> entaxis-ui::BorrowView {
    let free = revision == 0;
    let message = if !allowed {
        "A library membership is required."
    } else if mine {
        "You borrowed this book."
    } else if free {
        "One copy is available."
    } else {
        "Another reader borrowed this book."
    };
    eui_borrow(
        "state",
        if allowed && free { "available" } else { "unavailable" },
        message,
        revision,
    )
}

/// The caller's opaque request ID is a bounded URL segment.
fn library_request(request: String) -> Bool {
    matches_regex(request, "^[a-zA-Z0-9_-]{1,64}$")
}

examples library_request {
    case("") => false;
    case("../../") => false;
    case("0cd768a0-e61c-4544-8299-61c8cb7c2d01") => true;
}

/// The loan lasts for the life of this fixture. A fresh process starts with one free copy.
#[domain(lending)]
system LibraryHost {
    params {
        /// Closed by default. The fixture issuer supplies a fresh public key.
        key: VerificationKey = {kty: "OKP", crv: "Ed25519", x: ""};
        /// The peers participating in the race.
        members: List<String> = ["reader-a", "reader-b"];
    }

    state {
        owner: String = "";
        request: String = "";
        revision: Int = 0;
    }

    caller: token {
        alg: "EdDSA",
        key: params.key,
        issuer: "https://library.invalid",
        audience: "entaxis-ui-library",
        claims: Reader,
    }

    invariant state.revision == 0 || state.revision == 1;
    invariant (state.owner == "") == (state.revision == 0);
    invariant (state.request == "") == (state.revision == 0);
    invariant state.revision == 0 || contains(params.members, state.owner);

    /// The public, current offer, including the host's decision on the session.
    #[http({method: "GET", path: "/offer"})]
    query offer() -> entaxis-ui::BorrowView {
        library_offer(
            caller.sub != "" && contains(params.members, caller.sub),
            state.owner == caller.sub,
            state.revision,
        )
    }

    /// The host rechecks the grant and the book before inspecting state.
    #[http({
        method: "POST",
        path: "/borrow",
        status: {
            ok: 204,
            forbidden: 403,
            "unknown-book": 404,
            "invalid-request": 400,
            conflict: 409,
            "already-committed": 409,
            unavailable: 409,
        },
    })]
    operation borrow(book: String, revision: Int, request: String) {
        require caller.sub != "" && contains(params.members, caller.sub) else forbidden;
        require book == "state" else unknown-book;
        require library_request(request) else invalid-request;
        require caller.sub != state.owner || request != state.request else already-committed;
        require revision == state.revision else conflict;
        require state.revision == 0 else unavailable;
        update {
            owner: caller.sub,
            request: request,
            revision: state.revision + 1,
        }
    }

    /// Reconcile a lost response without submitting another request.
    #[http({method: "GET", path: "/receipts/{request}", status: {"invalid-request": 400}})]
    query receipt(request: String) -> Receipt {
        require library_request(request) else invalid-request;
        {
            committed: caller.sub == state.owner && state.request == request,
            offer: library_offer(
                caller.sub != "" && contains(params.members, caller.sub),
                state.owner == caller.sub,
                state.revision,
            ),
        }
    }

    /// I02. Two readers saw the same offer. One loan and a refreshed public explanation.
    scenario readers-race {
        step offer() caller {sub: "reader-a"} expect { result.enabled && result.revision == 0; };
        step offer() caller {sub: "reader-b"} expect { result.enabled && result.revision == 0; };
        step borrow(book: "state", revision: 0, request: "one") caller {sub: "reader-a"};
        step borrow(
            book: "state",
            revision: 0,
            request: "two",
        ) caller {sub: "reader-b"} refused(conflict);
        step borrow(
            book: "state",
            revision: 1,
            request: "two",
        ) caller {sub: "reader-b"} refused(unavailable);
        step receipt(request: "one") caller {sub: "reader-b"} expect {
            !result.committed && !result.offer.enabled;
            result.offer.message == "Another reader borrowed this book.";
        };
        expect {
            state.owner == "reader-a" && state.request == "one" && state.revision == 1;
        }
    }

    /// I03. The host committed before the response was lost. Even a replay is harmless.
    scenario lost-response {
        step borrow(book: "state", revision: 0, request: "one") caller {sub: "reader-a"};
        step receipt(request: "one") caller {sub: "reader-a"} expect {
            result.committed && result.offer.revision == 1 && !result.offer.enabled;
            result.offer.message == "You borrowed this book.";
        };
        step receipt(request: "other") caller {sub: "reader-a"} expect { !result.committed; };
        step borrow(
            book: "state",
            revision: 0,
            request: "one",
        ) caller {sub: "reader-a"} refused(already-committed);
        expect {
            state.owner == "reader-a" && state.request == "one" && state.revision == 1;
        }
    }

    /// A named action, a forged input and a valid token without membership confer no grant.
    scenario deny {
        step borrow(book: "state", revision: 0, request: "x") reason(unauthenticated);
        step borrow(
            book: "state",
            revision: 0,
            request: "x",
        ) caller {sub: "reader-a"} flaw(expiry) reason(unauthenticated);
        step borrow(
            book: "state",
            revision: 0,
            request: "x",
        ) caller {sub: "reader-a"} flaw(signature) reason(unauthenticated);
        step borrow(
            book: "state",
            revision: 0,
            request: "x",
        ) caller {sub: "reader-a"} flaw(audience) reason(unauthenticated);
        step borrow(
            book: "state",
            revision: 0,
            request: "x",
        ) caller {sub: "reader-a"} flaw(token) reason(unauthenticated);
        step offer() caller {sub: "guest"} expect { !result.enabled; };
        step borrow(
            book: "state",
            revision: 0,
            request: "x",
        ) caller {sub: "guest"} refused(forbidden);
        step borrow(
            book: "other",
            revision: 0,
            request: "x",
        ) caller {sub: "reader-a"} refused(unknown-book);
        step borrow(
            book: "state",
            revision: 0,
            request: "",
        ) caller {sub: "reader-a"} refused(invalid-request);
        step receipt(request: "") caller {sub: "reader-a"} refused(invalid-request);
        step borrow(
            book: "state",
            revision: 1,
            request: "x",
        ) caller {sub: "reader-a"} refused(conflict);
        expect {
            state.owner == "" && state.revision == 0 && state.request == "";
        }
    }

    /// Across both readers the single copy can have at most one owner.
    property one-loan {
        formula: "AG invariants";
    }

    /// Check that either reader can win.
    property both-can-borrow {
        formula: "EF {state.owner == 'reader-a'} && EF {state.owner == 'reader-b'}";
    }

    explore {
        depth: 3;
        inputs: {
            borrow: [
                {caller: {sub: "reader-a"}, book: "state", revision: 0, request: "one"},
                {caller: {sub: "reader-b"}, book: "state", revision: 0, request: "two"},
                {caller: {sub: "reader-b"}, book: "state", revision: 1, request: "three"},
                {caller: {sub: "reader-a"}, book: "other", revision: 0, request: "one"},
                {caller: {sub: "reader-a"}, book: "state", revision: 0, request: ""},
                {caller: {sub: "guest"}, book: "state", revision: 0, request: "one"},
            ],
        };
    }
}
