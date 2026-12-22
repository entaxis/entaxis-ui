spec 0.3

package ui::kit;

use ui;

// The value of a Property.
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
    content: ui::ResultKind.Inline;
}

Body kitPropertyValue_n0 {
    form: ui::BodyForm.Element;
    element: kitPropertyValue_n0_el;
}

Element kitPropertyValue_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionDetails;
    anchor: kitPropertyValue_n0_id;
    text: kitPropertyValue_n0_runs;
}

Binding kitPropertyValue_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitPropertyValue_n0_runs {
    runs: [kitPropertyValue_n0_r0];
}

Run kitPropertyValue_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitPropertyValue_n0_r0_slot;
}

SlotRef kitPropertyValue_n0_r0_slot {
    name: "children";
}
