spec 0.3

package ui::kit;

use ui;

// One named value of Properties, its PropertyName then its PropertyValue.
Component kitProperty {
    symbol: "Property";
    parameters: [kitProperty_p_id];
    slots: [kitProperty_s_children];
    body: kitProperty_n0;
}

Parameter kitProperty_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitProperty_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitProperty_n0 {
    form: ui::BodyForm.Element;
    element: kitProperty_n0_el;
}

Element kitProperty_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionGroup;
    anchor: kitProperty_n0_id;
    children: [kitProperty_n1];
}

Binding kitProperty_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitProperty_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitProperty_n1_slot;
}

SlotRef kitProperty_n1_slot {
    name: "children";
}
