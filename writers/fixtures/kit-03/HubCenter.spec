spec 0.3

package ui::kit;

use ui;

// The center of a Hub, an icon and a name on the accent color.
Component kitHubCenter {
    symbol: "HubCenter";
    parameters: [kitHubCenter_p_id];
    slots: [kitHubCenter_s_children];
    body: kitHubCenter_n0;
}

Parameter kitHubCenter_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHubCenter_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHubCenter_n0 {
    form: ui::BodyForm.Element;
    element: kitHubCenter_n0_el;
}

Element kitHubCenter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitHubCenter_n0_id;
    appearance: kitHubCenter_n0_app;
    semantics: kitHubCenter_n0_sem;
    children: [kitHubCenter_n1];
}

Binding kitHubCenter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHubCenter_n0_app {
    variant: kitHubCenter_n0_variant;
}

TextRuns kitHubCenter_n0_variant {
    runs: [kitHubCenter_n0_variant_r0];
}

Run kitHubCenter_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub-center";
}

Semantics kitHubCenter_n0_sem {
    role: ui::Role.Group;
}

Body kitHubCenter_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHubCenter_n1_slot;
}

SlotRef kitHubCenter_n1_slot {
    name: "children";
}
