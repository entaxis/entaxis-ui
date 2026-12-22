spec 0.3

package ui::kit;

use ui;

// A section heading.
Component kitSubheading {
    symbol: "Subheading";
    parameters: [kitSubheading_p_id];
    slots: [kitSubheading_s_children];
    body: kitSubheading_n0;
}

Parameter kitSubheading_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitSubheading_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitSubheading_n0 {
    form: ui::BodyForm.Element;
    element: kitSubheading_n0_el;
}

Element kitSubheading_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitSubheading_n0_id;
    text: kitSubheading_n0_runs;
    appearance: kitSubheading_n0_app;
    semantics: kitSubheading_n0_sem;
}

Binding kitSubheading_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitSubheading_n0_runs {
    runs: [kitSubheading_n0_r0];
}

Run kitSubheading_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitSubheading_n0_r0_slot;
}

SlotRef kitSubheading_n0_r0_slot {
    name: "children";
}

Appearance kitSubheading_n0_app {
    variant: kitSubheading_n0_variant;
}

TextRuns kitSubheading_n0_variant {
    runs: [kitSubheading_n0_variant_r0];
}

Run kitSubheading_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-subheading";
}

Semantics kitSubheading_n0_sem {
    role: ui::Role.Subheading;
}
