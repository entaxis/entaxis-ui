spec 0.3

package ui::kit;

use ui;

// A list of named values; each child is one Property. The names line up in a column, and a value goes below its name where the list is narrow.
Component kitProperties {
    symbol: "Properties";
    parameters: [kitProperties_p_id];
    slots: [kitProperties_s_children];
    body: kitProperties_n0;
}

Parameter kitProperties_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitProperties_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitProperties_n0 {
    form: ui::BodyForm.Element;
    element: kitProperties_n0_el;
}

Element kitProperties_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionList;
    anchor: kitProperties_n0_id;
    appearance: kitProperties_n0_app;
    children: [kitProperties_n1];
}

Binding kitProperties_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitProperties_n0_app {
    variant: kitProperties_n0_variant;
}

TextRuns kitProperties_n0_variant {
    runs: [kitProperties_n0_variant_r0];
}

Run kitProperties_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-properties";
}

Body kitProperties_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitProperties_n1_slot;
}

SlotRef kitProperties_n1_slot {
    name: "children";
}
