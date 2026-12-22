spec 0.3

package ui::kit;

use ui;

// A short note that an action is available, such as the state an event leaves; a Disclosure that holds one is available, as one given available is, and the first available one in an ActionRow is its primary action.
Component kitAvailable {
    symbol: "Available";
    parameters: [kitAvailable_p_id];
    slots: [kitAvailable_s_children];
    body: kitAvailable_n0;
}

Parameter kitAvailable_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitAvailable_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitAvailable_n0 {
    form: ui::BodyForm.Element;
    element: kitAvailable_n0_el;
}

Element kitAvailable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitAvailable_n0_id;
    text: kitAvailable_n0_runs;
    appearance: kitAvailable_n0_app;
    semantics: kitAvailable_n0_sem;
}

Binding kitAvailable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitAvailable_n0_runs {
    runs: [kitAvailable_n0_r0];
}

Run kitAvailable_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitAvailable_n0_r0_slot;
}

SlotRef kitAvailable_n0_r0_slot {
    name: "children";
}

Appearance kitAvailable_n0_app {
    variant: kitAvailable_n0_variant;
}

TextRuns kitAvailable_n0_variant {
    runs: [kitAvailable_n0_variant_r0];
}

Run kitAvailable_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-available";
}

Semantics kitAvailable_n0_sem {
    role: ui::Role.Paragraph;
}
