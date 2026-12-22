spec 0.3

package ui::kit;

use ui;

// Body text.
Component kitParagraph {
    symbol: "Paragraph";
    parameters: [kitParagraph_p_id];
    slots: [kitParagraph_s_children];
    body: kitParagraph_n0;
}

Parameter kitParagraph_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitParagraph_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitParagraph_n0 {
    form: ui::BodyForm.Element;
    element: kitParagraph_n0_el;
}

Element kitParagraph_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitParagraph_n0_id;
    text: kitParagraph_n0_runs;
    appearance: kitParagraph_n0_app;
    semantics: kitParagraph_n0_sem;
}

Binding kitParagraph_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitParagraph_n0_runs {
    runs: [kitParagraph_n0_r0];
}

Run kitParagraph_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitParagraph_n0_r0_slot;
}

SlotRef kitParagraph_n0_r0_slot {
    name: "children";
}

Appearance kitParagraph_n0_app {
    variant: kitParagraph_n0_variant;
}

TextRuns kitParagraph_n0_variant {
    runs: [kitParagraph_n0_variant_r0];
}

Run kitParagraph_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-paragraph";
}

Semantics kitParagraph_n0_sem {
    role: ui::Role.Paragraph;
}
