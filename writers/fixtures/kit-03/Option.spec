spec 0.3

package ui::kit;

use ui;

// One member of a Choice; its value is what the Choice gives the draft, its visible text can change independently.
Component kitOption {
    symbol: "Option";
    parameters: [kitOption_p_id, kitOption_p_value];
    slots: [kitOption_s_children];
    body: kitOption_n0;
}

Parameter kitOption_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitOption_p_value {
    name: "value";
    valueType: "Text";
}

SlotDecl kitOption_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitOption_n0 {
    form: ui::BodyForm.Element;
    element: kitOption_n0_el;
}

Element kitOption_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitOption_n0_id;
    text: kitOption_n0_runs;
    value: kitOption_n0_value;
    semantics: kitOption_n0_sem;
}

Binding kitOption_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitOption_n0_runs {
    runs: [kitOption_n0_r0];
}

Run kitOption_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitOption_n0_r0_slot;
}

SlotRef kitOption_n0_r0_slot {
    name: "children";
}

TextRuns kitOption_n0_value {
    runs: [kitOption_n0_value_r0];
}

Run kitOption_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitOption_n0_value_r0_v;
}

Binding kitOption_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}

Semantics kitOption_n0_sem {
    role: ui::Role.Option;
    control: ui::Control.Option;
}
