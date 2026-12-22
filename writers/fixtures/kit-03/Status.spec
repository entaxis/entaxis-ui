spec 0.3

package ui::kit;

use ui;

// A short status beside a title, set off in the accent color.
Component kitStatus {
    symbol: "Status";
    parameters: [kitStatus_p_id];
    slots: [kitStatus_s_children];
    body: kitStatus_n0;
}

Parameter kitStatus_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitStatus_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitStatus_n0 {
    form: ui::BodyForm.Element;
    element: kitStatus_n0_el;
}

Element kitStatus_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitStatus_n0_id;
    text: kitStatus_n0_runs;
    appearance: kitStatus_n0_app;
    semantics: kitStatus_n0_sem;
}

Binding kitStatus_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitStatus_n0_runs {
    runs: [kitStatus_n0_r0];
}

Run kitStatus_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitStatus_n0_r0_slot;
}

SlotRef kitStatus_n0_r0_slot {
    name: "children";
}

Appearance kitStatus_n0_app {
    variant: kitStatus_n0_variant;
}

TextRuns kitStatus_n0_variant {
    runs: [kitStatus_n0_variant_r0];
}

Run kitStatus_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-status";
}

Semantics kitStatus_n0_sem {
    role: ui::Role.Paragraph;
}
