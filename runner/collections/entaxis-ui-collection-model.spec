/// A disposable review proves both effects and verifies that cancellation is inert.
package entaxis-ui-collection-model;
layer world;

/// A successful transport response is only an acknowledgement.
domain collections;

/// An owner read is always independent of the submitted form and its acknowledgement.
enum Observation { matched, missing, changed }

/// A review can remove only the fresh row it proved was created.
enum Phase { ready, acknowledged, visible, confirming, cancelled, removed, verified }

/// The web target performs the accepted completion witness. Refusal witnesses stay in Core.
#[domain(collections)]
system Collection {
    state {
        phase: Phase = "ready";
        kept: Bool = false;
    }

    invariant !contains(["removed", "verified"], state.phase) || state.kept;
    invariant !state.kept || contains(
        ["visible", "confirming", "removed", "verified"],
        state.phase,
    );

    measure writes = if state.phase == "ready" {
            0
        } else if contains(["removed", "verified"], state.phase) {
            2
        } else {
            1
        };

    operation create() {
        require state.phase == "ready" else already-created;
        update {
            phase: "acknowledged",
        }
    }

    operation readback(result: Observation) {
        require state.phase == "acknowledged" else unexpected-read;
        require result == "matched" else creation-unverified;
        update {
            phase: "visible",
        }
    }

    operation request_removal() {
        require state.phase == "visible" else missing-row;
        update {
            phase: "confirming",
        }
    }

    operation cancel() {
        require state.phase == "confirming" && !state.kept else unexpected-cancel;
        update {
            phase: "cancelled",
        }
    }

    operation retain(result: Observation) {
        require state.phase == "cancelled" else expected-cancel;
        require result == "matched" else cancellation-changed-data;
        update {
            phase: "visible",
            kept: true,
        }
    }

    operation remove() {
        require state.phase == "confirming" else missing-confirmation;
        require state.kept else cancellation-unverified;
        update {
            phase: "removed",
        }
    }

    operation restore(result: Observation) {
        require state.phase == "removed" else unexpected-removal;
        require result == "matched" else deletion-unverified;
        update {
            phase: "verified",
        }
    }

    scenario lost {
        step create();
        step readback(result: "missing") refused(creation-unverified);
        step request_removal() refused(missing-row);
        expect {
            measures.writes == 1;
        }
    }

    scenario round_trip {
        step create();
        step readback(result: "matched");
        step request_removal();
        step remove() refused(cancellation-unverified);
        step cancel();
        step retain(result: "changed") refused(cancellation-changed-data);
        step retain(result: "matched");
        step request_removal();
        step remove();
        step restore(result: "changed") refused(deletion-unverified);
        step restore(result: "matched") expect {
            state.phase == "verified" && measures.writes == 2;
        };
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 10;
        seed: 104729;
    }
}
