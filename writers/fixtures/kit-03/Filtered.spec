spec 0.3

package ui::kit;

use ui;

// Rows and the Filter components that choose which of them show, with a FilterCount that says how many do. A row is an item of the list, or a row of the table, it holds. It shows while it holds every value chosen, each as a Badge of that facet. Without scripts every row shows and the filters are gone.
Component kitFiltered {
    symbol: "Filtered";
    parameters: [kitFiltered_p_id];
    slots: [kitFiltered_s_children];
    body: kitFiltered_n0;
}

Parameter kitFiltered_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitFiltered_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitFiltered_n0 {
    form: ui::BodyForm.Element;
    element: kitFiltered_n0_el;
}

Element kitFiltered_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitFiltered_n0_id;
    appearance: kitFiltered_n0_app;
    semantics: kitFiltered_n0_sem;
    children: [kitFiltered_n1];
}

Binding kitFiltered_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitFiltered_n0_app {
    variant: kitFiltered_n0_variant;
}

TextRuns kitFiltered_n0_variant {
    runs: [kitFiltered_n0_variant_r0];
}

Run kitFiltered_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-filtered";
}

Semantics kitFiltered_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Filtered;
}

Body kitFiltered_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitFiltered_n1_slot;
}

SlotRef kitFiltered_n1_slot {
    name: "children";
}
