spec 0.3

package ui::kit;

use ui;

// A cell of a TableRow without a value, such as the one of a total row under a column that has no total.
Component kitEmptyCell {
    symbol: "EmptyCell";
    parameters: [kitEmptyCell_p_id];
    body: kitEmptyCell_n0;
}

Parameter kitEmptyCell_p_id {
    name: "id";
    valueType: "Text";
}

Body kitEmptyCell_n0 {
    form: ui::BodyForm.Element;
    element: kitEmptyCell_n0_el;
}

Element kitEmptyCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitEmptyCell_n0_id;
}

Binding kitEmptyCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}
