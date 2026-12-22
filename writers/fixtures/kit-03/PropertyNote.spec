spec 0.3

package ui::kit;

use ui;

// A muted note in place of the value of a Property, such as the word a page shows for an empty text.
Component kitPropertyNote {
    symbol: "PropertyNote";
    parameters: [kitPropertyNote_p_id];
    slots: [kitPropertyNote_s_children];
    body: kitPropertyNote_n0;
}

Parameter kitPropertyNote_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPropertyNote_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitPropertyNote_n0 {
    form: ui::BodyForm.Element;
    element: kitPropertyNote_n0_el;
}

Element kitPropertyNote_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionDetails;
    anchor: kitPropertyNote_n0_id;
    text: kitPropertyNote_n0_runs;
    appearance: kitPropertyNote_n0_app;
}

Binding kitPropertyNote_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitPropertyNote_n0_runs {
    runs: [kitPropertyNote_n0_r0];
}

Run kitPropertyNote_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitPropertyNote_n0_r0_slot;
}

SlotRef kitPropertyNote_n0_r0_slot {
    name: "children";
}

Appearance kitPropertyNote_n0_app {
    variant: kitPropertyNote_n0_variant;
}

TextRuns kitPropertyNote_n0_variant {
    runs: [kitPropertyNote_n0_variant_r0];
}

Run kitPropertyNote_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-property-note";
}
