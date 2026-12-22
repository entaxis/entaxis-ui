spec 0.3

package ui::kit;

use ui;

// The labelled collection of one side of a Hub; its children are HubNode components, each joined to the center by a line.
Component kitHubNodes {
    symbol: "HubNodes";
    parameters: [kitHubNodes_p_id, kitHubNodes_p_label];
    slots: [kitHubNodes_s_children];
    body: kitHubNodes_n0;
}

Parameter kitHubNodes_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitHubNodes_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitHubNodes_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHubNodes_n0 {
    form: ui::BodyForm.Element;
    element: kitHubNodes_n0_el;
}

Element kitHubNodes_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitHubNodes_n0_id;
    appearance: kitHubNodes_n0_app;
    semantics: kitHubNodes_n0_sem;
    children: [kitHubNodes_n1];
}

Binding kitHubNodes_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHubNodes_n0_app {
    variant: kitHubNodes_n0_variant;
}

TextRuns kitHubNodes_n0_variant {
    runs: [kitHubNodes_n0_variant_r0];
}

Run kitHubNodes_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub-nodes";
}

Semantics kitHubNodes_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitHubNodes_n0_label;
}

TextRuns kitHubNodes_n0_label {
    runs: [kitHubNodes_n0_label_r0];
}

Run kitHubNodes_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitHubNodes_n0_label_r0_v;
}

Binding kitHubNodes_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitHubNodes_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHubNodes_n1_slot;
}

SlotRef kitHubNodes_n1_slot {
    name: "children";
}
