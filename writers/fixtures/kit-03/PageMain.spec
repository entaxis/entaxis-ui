spec 0.3

package ui::kit;

use ui;

// The main content of a page, once per page, beside its PageHeader and PageFooter and in no other landmark.
Component kitPageMain {
    symbol: "PageMain";
    parameters: [kitPageMain_p_id];
    slots: [kitPageMain_s_children];
    body: kitPageMain_n0;
}

Parameter kitPageMain_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPageMain_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPageMain_n0 {
    form: ui::BodyForm.Element;
    element: kitPageMain_n0_el;
}

Element kitPageMain_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitPageMain_n0_id;
    semantics: kitPageMain_n0_sem;
    children: [kitPageMain_n1];
}

Binding kitPageMain_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitPageMain_n0_sem {
    role: ui::Role.Main;
}

Body kitPageMain_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPageMain_n1_slot;
}

SlotRef kitPageMain_n1_slot {
    name: "children";
}
