/// One inspected component can own many distinct labels or scroll regions.
package entaxis-ui-static;
layer world;

/// State-dependent observations in a published site.
domain static-review;

/// A finding is actionable until every contributing leaf has independent evidence.
struct Evidence {
    measure: String,
    value: Int,
    leaves: Int,
    revealed: Int,
    scrolled: Int,
}

/// Keyboard evidence can explain horizontal scrolling but never clipping or occlusion.
fn classify(row: Evidence) -> String {
    if row.measure == "hidden" && row.leaves > 0 && row.value == row.leaves
        && row.revealed == row.leaves
        && row.scrolled == 0 {
        "inactive"
    } else if row.measure == "overflow" && row.value > 1 && row.leaves > 0
        && row.scrolled == row.leaves
        && row.revealed == 0 {
        "scroll"
    } else {
        "actionable"
    }
}

examples classify {
    case({measure: "hidden", value: 2, leaves: 2, revealed: 1, scrolled: 0}) => "actionable";
    case({measure: "hidden", value: 2, leaves: 2, revealed: 2, scrolled: 0}) => "inactive";
    case({measure: "overflow", value: 9, leaves: 2, revealed: 0, scrolled: 1}) => "actionable";
    case({measure: "overflow", value: 9, leaves: 2, revealed: 0, scrolled: 2}) => "scroll";
    case({measure: "clipped", value: 1, leaves: 1, revealed: 1, scrolled: 0}) => "actionable";
    case({measure: "object_text", value: 2, leaves: 1, revealed: 1, scrolled: 1}) => "actionable";
    case({measure: "occluded", value: 1, leaves: 1, revealed: 1, scrolled: 0}) => "actionable";
}

/// A fresh browser capture is the only source of evidence. A review does not modify the site.
#[domain(static-review)]
system Review {
    params {
        evidence: List<Evidence> = [];
    }

    state {
        dispositions: List<String> = [];
    }

    operation inspect() {
        update {
            dispositions: map(params.evidence, |row| classify(row)),
        }
    }

    scenario run {
        step inspect();
        expect {
            len(state.dispositions) == len(params.evidence);
        }
    }

    scenario partial {
        given {
            params: {
                evidence: [
                    {measure: "hidden", value: 2, leaves: 2, revealed: 1, scrolled: 0},
                    {measure: "overflow", value: 4, leaves: 1, revealed: 0, scrolled: 1},
                ],
            },
        }
        step inspect();
        expect {
            state.dispositions == ["actionable", "scroll"];
        }
    }
}
