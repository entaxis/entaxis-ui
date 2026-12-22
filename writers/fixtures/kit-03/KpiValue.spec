spec 0.3

package ui::kit;

use ui;

// The number of a Kpi, large.
Component kitKpiValue {
    symbol: "KpiValue";
    parameters: [kitKpiValue_p_id];
    slots: [kitKpiValue_s_children];
    body: kitKpiValue_n0;
}

Parameter kitKpiValue_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpiValue_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitKpiValue_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiValue_n0_el;
}

Element kitKpiValue_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitKpiValue_n0_id;
    text: kitKpiValue_n0_runs;
    appearance: kitKpiValue_n0_app;
    semantics: kitKpiValue_n0_sem;
}

Binding kitKpiValue_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitKpiValue_n0_runs {
    runs: [kitKpiValue_n0_r0];
}

Run kitKpiValue_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitKpiValue_n0_r0_slot;
}

SlotRef kitKpiValue_n0_r0_slot {
    name: "children";
}

Appearance kitKpiValue_n0_app {
    variant: kitKpiValue_n0_variant;
}

TextRuns kitKpiValue_n0_variant {
    runs: [kitKpiValue_n0_variant_r0];
}

Run kitKpiValue_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-value";
}

Semantics kitKpiValue_n0_sem {
    role: ui::Role.Paragraph;
}
