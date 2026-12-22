spec 0.3

package ui::kit;

use ui;

// A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. Leading rows of header cells head the columns; a header cell in another row heads its row.
Component kitDataTable {
    symbol: "DataTable";
    parameters: [kitDataTable_p_id];
    slots: [kitDataTable_s_children];
    body: kitDataTable_n0;
}

Parameter kitDataTable_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitDataTable_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitDataTable_n0 {
    form: ui::BodyForm.Element;
    element: kitDataTable_n0_el;
}

Element kitDataTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Table;
    anchor: kitDataTable_n0_id;
    children: [kitDataTable_n1];
}

Binding kitDataTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitDataTable_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitDataTable_n1_slot;
}

SlotRef kitDataTable_n1_slot {
    name: "children";
}
