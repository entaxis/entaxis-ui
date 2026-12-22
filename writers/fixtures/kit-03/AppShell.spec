spec 0.3

package ui::kit;

use ui;

// The frame of an application page, its Header first and its content below, as wide as the page.
Component kitAppShell {
    symbol: "AppShell";
    parameters: [kitAppShell_p_id];
    slots: [kitAppShell_s_children];
    body: kitAppShell_n0;
}

Parameter kitAppShell_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitAppShell_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitAppShell_n0 {
    form: ui::BodyForm.Element;
    element: kitAppShell_n0_el;
}

Element kitAppShell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitAppShell_n0_id;
    appearance: kitAppShell_n0_app;
    semantics: kitAppShell_n0_sem;
    children: [kitAppShell_n1];
}

Binding kitAppShell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitAppShell_n0_app {
    variant: kitAppShell_n0_variant;
}

TextRuns kitAppShell_n0_variant {
    runs: [kitAppShell_n0_variant_r0];
}

Run kitAppShell_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-app";
}

Semantics kitAppShell_n0_sem {
    role: ui::Role.Group;
}

Body kitAppShell_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitAppShell_n1_slot;
}

SlotRef kitAppShell_n1_slot {
    name: "children";
}
