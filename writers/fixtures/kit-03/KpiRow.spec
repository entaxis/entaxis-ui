spec 0.3

package ui::kit;

use ui;

// A row of key figures on one panel, each a Kpi, ruled apart; it wraps on narrow screens.
Component kitKpiRow {
    symbol: "KpiRow";
    parameters: [kitKpiRow_p_id];
    slots: [kitKpiRow_s_children];
    body: kitKpiRow_n0;
}

Parameter kitKpiRow_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpiRow_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitKpiRow_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiRow_n0_el;
}

Element kitKpiRow_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitKpiRow_n0_id;
    appearance: kitKpiRow_n0_app;
    semantics: kitKpiRow_n0_sem;
    children: [kitKpiRow_n1];
}

Binding kitKpiRow_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitKpiRow_n0_app {
    variant: kitKpiRow_n0_variant;
}

TextRuns kitKpiRow_n0_variant {
    runs: [kitKpiRow_n0_variant_r0];
}

Run kitKpiRow_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-row";
}

Semantics kitKpiRow_n0_sem {
    role: ui::Role.Group;
}

Body kitKpiRow_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitKpiRow_n1_slot;
}

SlotRef kitKpiRow_n1_slot {
    name: "children";
}
