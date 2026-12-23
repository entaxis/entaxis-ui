spec 0.3

package ui::kit;

use ui;

// How long something took, from since to until; without an until how long it has run, which counts on every second while the page is open. Each time is milliseconds since 1970 in UTC. asOf is the time of the answer that holds since, by the clock of its service; without it the clock of the page counts. Without a since it is empty.
Component kitAge {
    symbol: "Age";
    parameters: [kitAge_p_id, kitAge_p_since, kitAge_p_until, kitAge_p_asOf];
    body: kitAge_n0;
}

Parameter kitAge_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitAge_p_since {
    name: "since";
    valueType: "Option<Natural>";
}

Parameter kitAge_p_until {
    name: "until";
    valueType: "Option<Natural>";
}

Parameter kitAge_p_asOf {
    name: "asOf";
    valueType: "Option<Natural>";
}

Body kitAge_n0 {
    form: ui::BodyForm.Element;
    element: kitAge_n0_el;
}

Element kitAge_n0_el {
    id: "n0";
    kind: ui::ElementKind.Time;
    anchor: kitAge_n0_id;
    since: kitAge_n0_since;
    until: kitAge_n0_until;
    asOf: kitAge_n0_asOf;
    appearance: kitAge_n0_app;
}

Binding kitAge_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Binding kitAge_n0_since {
    expression: "since";
    dependencies: ["since"];
}

Binding kitAge_n0_until {
    expression: "until";
    dependencies: ["until"];
}

Binding kitAge_n0_asOf {
    expression: "asOf";
    dependencies: ["asOf"];
}

Appearance kitAge_n0_app {
    variant: kitAge_n0_variant;
}

TextRuns kitAge_n0_variant {
    runs: [kitAge_n0_variant_r0];
}

Run kitAge_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-age";
}
