spec 0.3

package ui::kit;

use ui;

// A data cell of a TableRow; it holds text, or kit elements such as a badge, a link or a form with its button.
Component kitTableCell {
    symbol: "TableCell";
    parameters: [kitTableCell_p_id];
    slots: [kitTableCell_s_children];
    body: kitTableCell_n0;
}

Parameter kitTableCell_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitTableCell_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitTableCell_n0 {
    form: ui::BodyForm.Element;
    element: kitTableCell_n0_el;
}

Element kitTableCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitTableCell_n0_id;
    children: [kitTableCell_n1];
}

Binding kitTableCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitTableCell_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitTableCell_n1_slot;
}

SlotRef kitTableCell_n1_slot {
    name: "children";
}
