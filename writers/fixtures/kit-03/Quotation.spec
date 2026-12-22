spec 0.3

package ui::kit;

use ui;

// A passage quoted from elsewhere, set apart from the text around it.
Component kitQuotation {
    symbol: "Quotation";
    parameters: [kitQuotation_p_id];
    slots: [kitQuotation_s_children];
    body: kitQuotation_n0;
}

Parameter kitQuotation_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitQuotation_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitQuotation_n0 {
    form: ui::BodyForm.Element;
    element: kitQuotation_n0_el;
}

Element kitQuotation_n0_el {
    id: "n0";
    kind: ui::ElementKind.Quote;
    anchor: kitQuotation_n0_id;
    text: kitQuotation_n0_runs;
}

Binding kitQuotation_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitQuotation_n0_runs {
    runs: [kitQuotation_n0_r0];
}

Run kitQuotation_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitQuotation_n0_r0_slot;
}

SlotRef kitQuotation_n0_r0_slot {
    name: "children";
}
