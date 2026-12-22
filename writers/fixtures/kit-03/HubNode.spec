spec 0.3

package ui::kit;

use ui;

// One entry of a HubNodes, an icon and a TextLink in a box; the whole box is the link.
Component kitHubNode {
    symbol: "HubNode";
    parameters: [kitHubNode_p_id];
    slots: [kitHubNode_s_children];
    body: kitHubNode_n0;
}

Parameter kitHubNode_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHubNode_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHubNode_n0 {
    form: ui::BodyForm.Element;
    element: kitHubNode_n0_el;
}

Element kitHubNode_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitHubNode_n0_id;
    appearance: kitHubNode_n0_app;
    semantics: kitHubNode_n0_sem;
    children: [kitHubNode_n1];
}

Binding kitHubNode_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHubNode_n0_app {
    variant: kitHubNode_n0_variant;
}

TextRuns kitHubNode_n0_variant {
    runs: [kitHubNode_n0_variant_r0];
}

Run kitHubNode_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub-node";
}

Semantics kitHubNode_n0_sem {
    role: ui::Role.Group;
}

Body kitHubNode_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHubNode_n1_slot;
}

SlotRef kitHubNode_n1_slot {
    name: "children";
}
