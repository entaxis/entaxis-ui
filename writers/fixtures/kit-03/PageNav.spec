spec 0.3

package ui::kit;

use ui;

// A set of links of the site, named by its label.
Component kitPageNav {
    symbol: "PageNav";
    parameters: [kitPageNav_p_id, kitPageNav_p_label];
    slots: [kitPageNav_s_children];
    body: kitPageNav_n0;
}

Parameter kitPageNav_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitPageNav_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitPageNav_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPageNav_n0 {
    form: ui::BodyForm.Element;
    element: kitPageNav_n0_el;
}

Element kitPageNav_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitPageNav_n0_id;
    semantics: kitPageNav_n0_sem;
    children: [kitPageNav_n1];
}

Binding kitPageNav_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitPageNav_n0_sem {
    role: ui::Role.Navigation;
    label: kitPageNav_n0_label;
}

TextRuns kitPageNav_n0_label {
    runs: [kitPageNav_n0_label_r0];
}

Run kitPageNav_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitPageNav_n0_label_r0_v;
}

Binding kitPageNav_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitPageNav_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPageNav_n1_slot;
}

SlotRef kitPageNav_n1_slot {
    name: "children";
}
