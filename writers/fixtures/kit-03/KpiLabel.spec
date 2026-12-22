spec 0.3

package ui::kit;

use ui;

// What a Kpi measures, small and muted below its number.
Component kitKpiLabel {
    symbol: "KpiLabel";
    parameters: [kitKpiLabel_p_id];
    slots: [kitKpiLabel_s_children];
    body: kitKpiLabel_n0;
}

Parameter kitKpiLabel_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpiLabel_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitKpiLabel_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiLabel_n0_el;
}

Element kitKpiLabel_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitKpiLabel_n0_id;
    text: kitKpiLabel_n0_runs;
    appearance: kitKpiLabel_n0_app;
    semantics: kitKpiLabel_n0_sem;
}

Binding kitKpiLabel_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitKpiLabel_n0_runs {
    runs: [kitKpiLabel_n0_r0];
}

Run kitKpiLabel_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitKpiLabel_n0_r0_slot;
}

SlotRef kitKpiLabel_n0_r0_slot {
    name: "children";
}

Appearance kitKpiLabel_n0_app {
    variant: kitKpiLabel_n0_variant;
}

TextRuns kitKpiLabel_n0_variant {
    runs: [kitKpiLabel_n0_variant_r0];
}

Run kitKpiLabel_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-label";
}

Semantics kitKpiLabel_n0_sem {
    role: ui::Role.Paragraph;
}
