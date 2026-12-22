spec 0.3

package ui::kit;

use ui;

// A short note why an action is unavailable; it shows only in a Disclosure that is not available, neither given available true nor holding an Available note, and a closed Disclosure in an ActionRow that is not available is hidden.
Component kitUnavailable {
    symbol: "Unavailable";
    parameters: [kitUnavailable_p_id];
    slots: [kitUnavailable_s_children];
    body: kitUnavailable_n0;
}

Parameter kitUnavailable_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitUnavailable_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitUnavailable_n0 {
    form: ui::BodyForm.Element;
    element: kitUnavailable_n0_el;
}

Element kitUnavailable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitUnavailable_n0_id;
    text: kitUnavailable_n0_runs;
    appearance: kitUnavailable_n0_app;
    semantics: kitUnavailable_n0_sem;
}

Binding kitUnavailable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitUnavailable_n0_runs {
    runs: [kitUnavailable_n0_r0];
}

Run kitUnavailable_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitUnavailable_n0_r0_slot;
}

SlotRef kitUnavailable_n0_r0_slot {
    name: "children";
}

Appearance kitUnavailable_n0_app {
    variant: kitUnavailable_n0_variant;
}

TextRuns kitUnavailable_n0_variant {
    runs: [kitUnavailable_n0_variant_r0];
}

Run kitUnavailable_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-unavailable";
}

Semantics kitUnavailable_n0_sem {
    role: ui::Role.Paragraph;
}
