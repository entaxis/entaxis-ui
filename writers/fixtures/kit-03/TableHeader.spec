spec 0.3

package ui::kit;

use ui;

// A header cell of a TableRow; it heads its column in a row of header cells, else its row.
Component kitTableHeader {
    symbol: "TableHeader";
    parameters: [kitTableHeader_p_id];
    slots: [kitTableHeader_s_children];
    body: kitTableHeader_n0;
}

Parameter kitTableHeader_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitTableHeader_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitTableHeader_n0 {
    form: ui::BodyForm.Element;
    element: kitTableHeader_n0_el;
}

Element kitTableHeader_n0_el {
    id: "n0";
    kind: ui::ElementKind.HeaderCell;
    anchor: kitTableHeader_n0_id;
    text: kitTableHeader_n0_runs;
}

Binding kitTableHeader_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitTableHeader_n0_runs {
    runs: [kitTableHeader_n0_r0];
}

Run kitTableHeader_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitTableHeader_n0_r0_slot;
}

SlotRef kitTableHeader_n0_r0_slot {
    name: "children";
}
