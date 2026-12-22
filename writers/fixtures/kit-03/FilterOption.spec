spec 0.3

package ui::kit;

use ui;

// One value of a Filter, chosen by its text; its value is the text of the rows' badges it chooses, and one without a value chooses every row.
Component kitFilterOption {
    symbol: "FilterOption";
    parameters: [kitFilterOption_p_id, kitFilterOption_p_value];
    slots: [kitFilterOption_s_children];
    body: kitFilterOption_n0;
}

Parameter kitFilterOption_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitFilterOption_p_value {
    name: "value";
    valueType: "Option<Text>";
}

SlotDecl kitFilterOption_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitFilterOption_n0 {
    form: ui::BodyForm.Element;
    element: kitFilterOption_n0_el;
}

Element kitFilterOption_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitFilterOption_n0_id;
    text: kitFilterOption_n0_runs;
    value: kitFilterOption_n0_value;
    semantics: kitFilterOption_n0_sem;
}

Binding kitFilterOption_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitFilterOption_n0_runs {
    runs: [kitFilterOption_n0_r0];
}

Run kitFilterOption_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitFilterOption_n0_r0_slot;
}

SlotRef kitFilterOption_n0_r0_slot {
    name: "children";
}

TextRuns kitFilterOption_n0_value {
    runs: [kitFilterOption_n0_value_r0];
}

Run kitFilterOption_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitFilterOption_n0_value_r0_v;
}

Binding kitFilterOption_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}

Semantics kitFilterOption_n0_sem {
    role: ui::Role.Option;
    control: ui::Control.Option;
}
