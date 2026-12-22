spec 0.3

package ui::kit;

use ui;

// The page title.
Component kitHeading {
    symbol: "Heading";
    parameters: [kitHeading_p_id];
    slots: [kitHeading_s_children];
    body: kitHeading_n0;
}

Parameter kitHeading_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHeading_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitHeading_n0 {
    form: ui::BodyForm.Element;
    element: kitHeading_n0_el;
}

Element kitHeading_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitHeading_n0_id;
    text: kitHeading_n0_runs;
    appearance: kitHeading_n0_app;
    semantics: kitHeading_n0_sem;
}

Binding kitHeading_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitHeading_n0_runs {
    runs: [kitHeading_n0_r0];
}

Run kitHeading_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitHeading_n0_r0_slot;
}

SlotRef kitHeading_n0_r0_slot {
    name: "children";
}

Appearance kitHeading_n0_app {
    variant: kitHeading_n0_variant;
}

TextRuns kitHeading_n0_variant {
    runs: [kitHeading_n0_variant_r0];
}

Run kitHeading_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-heading";
}

Semantics kitHeading_n0_sem {
    role: ui::Role.Heading;
}
