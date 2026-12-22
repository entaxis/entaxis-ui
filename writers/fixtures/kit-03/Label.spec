spec 0.3

package ui::kit;

use ui;

// A short muted label that names the row it starts.
Component kitLabel {
    symbol: "Label";
    parameters: [kitLabel_p_id];
    slots: [kitLabel_s_children];
    body: kitLabel_n0;
}

Parameter kitLabel_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitLabel_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitLabel_n0 {
    form: ui::BodyForm.Element;
    element: kitLabel_n0_el;
}

Element kitLabel_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitLabel_n0_id;
    text: kitLabel_n0_runs;
    appearance: kitLabel_n0_app;
    semantics: kitLabel_n0_sem;
}

Binding kitLabel_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitLabel_n0_runs {
    runs: [kitLabel_n0_r0];
}

Run kitLabel_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitLabel_n0_r0_slot;
}

SlotRef kitLabel_n0_r0_slot {
    name: "children";
}

Appearance kitLabel_n0_app {
    variant: kitLabel_n0_variant;
}

TextRuns kitLabel_n0_variant {
    runs: [kitLabel_n0_variant_r0];
}

Run kitLabel_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-label";
}

Semantics kitLabel_n0_sem {
    role: ui::Role.Paragraph;
}
