// entaxis-ui-fitting.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-fitting;
use entaxis-ui;

// line 134, system Fit: #[domain(layout)]
extend system Fit {
    objective compact {
        scenario: "trial";
        minimize: measures.rows;
        subject_to: measures.feasible == 1;
        vary: {
            one_until: {min: 544, max: 864, step: 64},
            two_until: {min: 896, max: 1280, step: 64},
        };
    }
}
