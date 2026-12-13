/// A data-free model of one inline submission and its subsequent layout review.
package entaxis-ui-inline;
layer world;

/// Readback precedes observation. Each additional viewport reuses the same submission.
domain inline;

/// The driver verifies the returned row and an independent read before recording readback.
enum Phase { ready, submitted, verified }

/// Distinct layout classes sampled for each submission.
enum Viewport { phone, tablet, desktop }

/// Model the order of the review. Actual measurements travel in separate observation trees.
#[domain(inline)]
system Review {
    state {
        phase: Phase = "ready";
        captured: List<Viewport> = [];
    }

    invariant state.phase == "verified" || len(state.captured) == 0;
    invariant len(state.captured) <= 3;

    measure writes = if state.phase == "ready" { 0 } else { 1 };

    measure observations = len(state.captured);

    operation submit() {
        require state.phase == "ready" else already-submitted;
        update {
            phase: "submitted",
        }
    }

    operation readback() {
        require state.phase == "submitted" else no-pending-submission;
        update {
            phase: "verified",
        }
    }

    operation observe(viewport: Viewport) {
        require state.phase == "verified" else missing-readback;
        require !contains(state.captured, viewport) else already-observed;
        update {
            captured: append(state.captured, viewport),
        }
    }

    scenario run {
        step submit() expect { state.phase == "submitted" && measures.writes == 1; };
        step readback() expect { state.phase == "verified" && measures.observations == 0; };
        step observe(viewport: "phone");
        step observe(viewport: "tablet");
        step observe(viewport: "desktop") expect {
            state.captured == ["phone", "tablet", "desktop"];
            measures.writes == 1 && measures.observations == 3;
        };
    }

    scenario out-of-order {
        step readback() refused(no-pending-submission);
        step submit();
        step observe(viewport: "phone") refused(missing-readback);
        step readback();
        step submit() refused(already-submitted);
        step observe(viewport: "phone");
        step observe(viewport: "phone") refused(already-observed);
        expect {
            state.captured == ["phone"] && measures.writes == 1;
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 6;
        seed: 104729;
    }
}
