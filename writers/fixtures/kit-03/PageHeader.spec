spec 0.3

package ui::kit;

use ui;

// The banner of a page, before its PageMain, which holds what every page of the site begins with, its first part, such as its Brand or title, at the start of the row and the rest at its end; a page with a PageHeader has a PageMain.
Component kitPageHeader {
    symbol: "PageHeader";
    parameters: [kitPageHeader_p_id];
    slots: [kitPageHeader_s_children];
    body: kitPageHeader_n0;
}

Parameter kitPageHeader_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitPageHeader_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitPageHeader_n0 {
    form: ui::BodyForm.Element;
    element: kitPageHeader_n0_el;
}

Element kitPageHeader_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitPageHeader_n0_id;
    appearance: kitPageHeader_n0_app;
    semantics: kitPageHeader_n0_sem;
    children: [kitPageHeader_n1];
}

Binding kitPageHeader_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitPageHeader_n0_app {
    variant: kitPageHeader_n0_variant;
}

TextRuns kitPageHeader_n0_variant {
    runs: [kitPageHeader_n0_variant_r0];
}

Run kitPageHeader_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-header";
}

Semantics kitPageHeader_n0_sem {
    role: ui::Role.Header;
}

Body kitPageHeader_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitPageHeader_n1_slot;
}

SlotRef kitPageHeader_n1_slot {
    name: "children";
}
