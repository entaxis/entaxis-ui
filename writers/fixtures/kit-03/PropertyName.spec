spec 0.3

package ui::kit;

use ui;

// The name of a Property.
Component kitPropertyName {
    symbol: "PropertyName";
    parameters: [kitPropertyName_p_id];
    slots: [kitPropertyName_s_children];
    body: kitPropertyName_n0;
}

Parameter kitPropertyName_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPropertyName_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitPropertyName_n0 {
    form: ui::BodyForm.Element;
    element: kitPropertyName_n0_el;
}

Element kitPropertyName_n0_el {
    id: "n0";
    kind: ui::ElementKind.DescriptionTerm;
    anchor: kitPropertyName_n0_id;
    text: kitPropertyName_n0_runs;
}

Binding kitPropertyName_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitPropertyName_n0_runs {
    runs: [kitPropertyName_n0_r0];
}

Run kitPropertyName_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitPropertyName_n0_r0_slot;
}

SlotRef kitPropertyName_n0_r0_slot {
    name: "children";
}
