spec 0.3

package ui::kit;

use ui;

// Announce the public status of an action or an access decision.
Component kitAccessNotice {
    symbol: "AccessNotice";
    parameters: [kitAccessNotice_p_id];
    slots: [kitAccessNotice_s_children];
    body: kitAccessNotice_n0;
}

Parameter kitAccessNotice_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitAccessNotice_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitAccessNotice_n0 {
    form: ui::BodyForm.Element;
    element: kitAccessNotice_n0_el;
}

Element kitAccessNotice_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitAccessNotice_n0_id;
    text: kitAccessNotice_n0_runs;
    appearance: kitAccessNotice_n0_app;
    semantics: kitAccessNotice_n0_sem;
}

Binding kitAccessNotice_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitAccessNotice_n0_runs {
    runs: [kitAccessNotice_n0_r0];
}

Run kitAccessNotice_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitAccessNotice_n0_r0_slot;
}

SlotRef kitAccessNotice_n0_r0_slot {
    name: "children";
}

Appearance kitAccessNotice_n0_app {
    variant: kitAccessNotice_n0_variant;
}

TextRuns kitAccessNotice_n0_variant {
    runs: [kitAccessNotice_n0_variant_r0];
}

Run kitAccessNotice_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-notice";
}

Semantics kitAccessNotice_n0_sem {
    role: ui::Role.Status;
    control: ui::Control.AccessNotice;
}
