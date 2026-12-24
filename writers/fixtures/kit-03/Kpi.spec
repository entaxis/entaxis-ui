spec 0.3

package ui::kit;

use ui;

// One key figure of a KpiRow, its KpiValue and optional KpiUnit on one line, then its KpiLabel, an optional KpiTrend and an optional KpiLine, its past behind the number.
Component kitKpi {
    symbol: "Kpi";
    parameters: [kitKpi_p_id];
    slots: [kitKpi_s_children];
    body: kitKpi_n0;
}

Parameter kitKpi_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitKpi_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitKpi_n0 {
    form: ui::BodyForm.Element;
    element: kitKpi_n0_el;
}

Element kitKpi_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitKpi_n0_id;
    appearance: kitKpi_n0_app;
    semantics: kitKpi_n0_sem;
    children: [kitKpi_n1];
}

Binding kitKpi_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitKpi_n0_app {
    variant: kitKpi_n0_variant;
}

TextRuns kitKpi_n0_variant {
    runs: [kitKpi_n0_variant_r0];
}

Run kitKpi_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi";
}

Semantics kitKpi_n0_sem {
    role: ui::Role.Group;
}

Body kitKpi_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitKpi_n1_slot;
}

SlotRef kitKpi_n1_slot {
    name: "children";
}
