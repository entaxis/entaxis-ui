spec 0.3

package ui::kit;

use ui;

// One item of the value of a Property shown as a chip, such as an item of a list or a flag; several follow its PropertyName in reading order.
Component kitPropertyChip {
    symbol: "PropertyChip";
    parameters: [kitPropertyChip_p_id];
    slots: [kitPropertyChip_s_children];
    body: kitPropertyChip_n0;
}

Parameter kitPropertyChip_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPropertyChip_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitPropertyChip_n0 {
    form: ui::BodyForm.Element;
    element: kitPropertyChip_n0_el;
}

Element kitPropertyChip_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionDetails;
    anchor: kitPropertyChip_n0_id;
    text: kitPropertyChip_n0_runs;
    appearance: kitPropertyChip_n0_app;
}

Binding kitPropertyChip_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitPropertyChip_n0_runs {
    runs: [kitPropertyChip_n0_r0];
}

Run kitPropertyChip_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitPropertyChip_n0_r0_slot;
}

SlotRef kitPropertyChip_n0_r0_slot {
    name: "children";
}

Appearance kitPropertyChip_n0_app {
    variant: kitPropertyChip_n0_variant;
}

TextRuns kitPropertyChip_n0_variant {
    runs: [kitPropertyChip_n0_variant_r0];
}

Run kitPropertyChip_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-property-chip";
}
