spec 0.3

package ui::kit;

use ui;

// The head of a Kpi, an icon and the KpiLabel on one line above its value.
Component kitKpiHead {
    symbol: "KpiHead";
    parameters: [kitKpiHead_p_id];
    slots: [kitKpiHead_s_children];
    body: kitKpiHead_n0;
}

Parameter kitKpiHead_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpiHead_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitKpiHead_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiHead_n0_el;
}

Element kitKpiHead_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitKpiHead_n0_id;
    appearance: kitKpiHead_n0_app;
    semantics: kitKpiHead_n0_sem;
    children: [kitKpiHead_n1];
}

Binding kitKpiHead_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitKpiHead_n0_app {
    variant: kitKpiHead_n0_variant;
}

TextRuns kitKpiHead_n0_variant {
    runs: [kitKpiHead_n0_variant_r0];
}

Run kitKpiHead_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-head";
}

Semantics kitKpiHead_n0_sem {
    role: ui::Role.Group;
}

Body kitKpiHead_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitKpiHead_n1_slot;
}

SlotRef kitKpiHead_n1_slot {
    name: "children";
}
