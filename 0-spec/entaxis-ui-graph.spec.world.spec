// entaxis-ui-graph.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-graph;

// line 244, system GraphSearch: #[domain(graph-layout)]
extend system GraphSearch {
    objective readable {
        scenario: "projection";
        maximize: measures.rank;
        subject_to: measures.feasible == 1;
        vary: {
            across: {min: 56, max: 112, step: 2},
            inset: {min: 4, max: 16, step: 4},
            margin: {min: 56, max: 64, step: 4},
        };
    }
}
