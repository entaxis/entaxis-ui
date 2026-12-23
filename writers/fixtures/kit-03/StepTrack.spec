spec 0.3

package ui::kit;

use ui;

// The steps a thing goes through, side by side in their order; each child is a Step. The steps of tracks one below the other stand in the same columns.
Component kitStepTrack {
    symbol: "StepTrack";
    parameters: [kitStepTrack_p_id];
    slots: [kitStepTrack_s_children];
    body: kitStepTrack_n0;
}

Parameter kitStepTrack_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitStepTrack_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitStepTrack_n0 {
    form: ui::BodyForm.Element;
    element: kitStepTrack_n0_el;
}

Element kitStepTrack_n0_el {
    id: "n0";
    kind: ui::ElementKind.OrderedList;
    anchor: kitStepTrack_n0_id;
    appearance: kitStepTrack_n0_app;
    children: [kitStepTrack_n1];
}

Binding kitStepTrack_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitStepTrack_n0_app {
    variant: kitStepTrack_n0_variant;
}

TextRuns kitStepTrack_n0_variant {
    runs: [kitStepTrack_n0_variant_r0];
}

Run kitStepTrack_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-step-track";
}

Body kitStepTrack_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitStepTrack_n1_slot;
}

SlotRef kitStepTrack_n1_slot {
    name: "children";
}
