spec 0.3

package ui::kit;

use ui;

// The value of a Property; it holds text, or kit elements such as a badge, a link or a list.
Component kitPropertyValue {
    symbol: "PropertyValue";
    parameters: [kitPropertyValue_p_id];
    slots: [kitPropertyValue_s_children];
    body: kitPropertyValue_n0;
}

Parameter kitPropertyValue_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPropertyValue_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPropertyValue_n0 {
    form: ui::BodyForm.Element;
    element: kitPropertyValue_n0_el;
}

Element kitPropertyValue_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionDetails;
    anchor: kitPropertyValue_n0_id;
    children: [kitPropertyValue_n1];
}

Binding kitPropertyValue_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitPropertyValue_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPropertyValue_n1_slot;
}

SlotRef kitPropertyValue_n1_slot {
    name: "children";
}
