spec 0.3

package ui::kit;

use ui;

// The content information of a page, after its PageMain, such as when and from what it was made; a page with a PageFooter has a PageMain.
Component kitPageFooter {
    symbol: "PageFooter";
    parameters: [kitPageFooter_p_id];
    slots: [kitPageFooter_s_children];
    body: kitPageFooter_n0;
}

Parameter kitPageFooter_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPageFooter_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPageFooter_n0 {
    form: ui::BodyForm.Element;
    element: kitPageFooter_n0_el;
}

Element kitPageFooter_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitPageFooter_n0_id;
    appearance: kitPageFooter_n0_app;
    semantics: kitPageFooter_n0_sem;
    children: [kitPageFooter_n1];
}

Binding kitPageFooter_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPageFooter_n0_app {
    variant: kitPageFooter_n0_variant;
}

TextRuns kitPageFooter_n0_variant {
    runs: [kitPageFooter_n0_variant_r0];
}

Run kitPageFooter_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-footer";
}

Semantics kitPageFooter_n0_sem {
    role: ui::Role.Footer;
}

Body kitPageFooter_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPageFooter_n1_slot;
}

SlotRef kitPageFooter_n1_slot {
    name: "children";
}
