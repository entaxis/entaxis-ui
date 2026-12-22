spec 0.3

package ui::kit;

use ui;

// The unit of a Kpi, small and muted beside its number.
Component kitKpiUnit {
    symbol: "KpiUnit";
    parameters: [kitKpiUnit_p_id];
    slots: [kitKpiUnit_s_children];
    body: kitKpiUnit_n0;
}

Parameter kitKpiUnit_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpiUnit_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitKpiUnit_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiUnit_n0_el;
}

Element kitKpiUnit_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitKpiUnit_n0_id;
    text: kitKpiUnit_n0_runs;
    appearance: kitKpiUnit_n0_app;
    semantics: kitKpiUnit_n0_sem;
}

Binding kitKpiUnit_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitKpiUnit_n0_runs {
    runs: [kitKpiUnit_n0_r0];
}

Run kitKpiUnit_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitKpiUnit_n0_r0_slot;
}

SlotRef kitKpiUnit_n0_r0_slot {
    name: "children";
}

Appearance kitKpiUnit_n0_app {
    variant: kitKpiUnit_n0_variant;
}

TextRuns kitKpiUnit_n0_variant {
    runs: [kitKpiUnit_n0_variant_r0];
}

Run kitKpiUnit_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-unit";
}

Semantics kitKpiUnit_n0_sem {
    role: ui::Role.Paragraph;
}
