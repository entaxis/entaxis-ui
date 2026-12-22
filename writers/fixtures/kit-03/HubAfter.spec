spec 0.3

package ui::kit;

use ui;

// What stands after the center of a Hub, a Label above its HubNodes; a side whose HubNodes has no item shows nothing.
Component kitHubAfter {
    symbol: "HubAfter";
    parameters: [kitHubAfter_p_id];
    slots: [kitHubAfter_s_children];
    body: kitHubAfter_n0;
}

Parameter kitHubAfter_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHubAfter_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHubAfter_n0 {
    form: ui::BodyForm.Element;
    element: kitHubAfter_n0_el;
}

Element kitHubAfter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitHubAfter_n0_id;
    appearance: kitHubAfter_n0_app;
    semantics: kitHubAfter_n0_sem;
    children: [kitHubAfter_n1];
}

Binding kitHubAfter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHubAfter_n0_app {
    variant: kitHubAfter_n0_variant;
}

TextRuns kitHubAfter_n0_variant {
    runs: [kitHubAfter_n0_variant_r0];
}

Run kitHubAfter_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub-after";
}

Semantics kitHubAfter_n0_sem {
    role: ui::Role.Group;
}

Body kitHubAfter_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHubAfter_n1_slot;
}

SlotRef kitHubAfter_n1_slot {
    name: "children";
}
