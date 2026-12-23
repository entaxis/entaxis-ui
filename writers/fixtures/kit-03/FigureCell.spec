spec 0.3

package ui::kit;

use ui;

// A cell of a TableRow with a number of its column, at the end of the cell with its thousands apart, so numbers below one another compare; digits is how many stand after its point, as many as it has without it. A number the data does not have shows unknownMessage, never 0.
Component kitFigureCell {
    symbol: "FigureCell";
    parameters: [kitFigureCell_p_id, kitFigureCell_p_number, kitFigureCell_p_unit, kitFigureCell_p_digits, kitFigureCell_p_unknownMessage];
    body: kitFigureCell_n0;
}

Parameter kitFigureCell_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitFigureCell_p_number {
    name: "number";
    valueType: "Option<Value>";
}

Parameter kitFigureCell_p_unit {
    name: "unit";
    valueType: "Option<Text>";
}

Parameter kitFigureCell_p_digits {
    name: "digits";
    valueType: "Option<Natural>";
}

Parameter kitFigureCell_p_unknownMessage {
    name: "unknownMessage";
    valueType: "Text";
    default: "unknown";
}

Body kitFigureCell_n0 {
    form: ui::BodyForm.Element;
    element: kitFigureCell_n0_el;
}

Element kitFigureCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitFigureCell_n0_id;
    unit: kitFigureCell_n0_unit;
    number: kitFigureCell_n0_number;
    digits: kitFigureCell_n0_digits;
    semantics: kitFigureCell_n0_sem;
}

Binding kitFigureCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitFigureCell_n0_unit {
    runs: [kitFigureCell_n0_unit_r0];
}

Run kitFigureCell_n0_unit_r0 {
    form: ui::RunForm.Binding;
    binding: kitFigureCell_n0_unit_r0_v;
}

Binding kitFigureCell_n0_unit_r0_v {
    expression: "unit";
    dependencies: ["unit"];
}

Binding kitFigureCell_n0_number {
    expression: "number";
    dependencies: ["number"];
}

Binding kitFigureCell_n0_digits {
    expression: "digits";
    dependencies: ["digits"];
}

Semantics kitFigureCell_n0_sem {
    messages: [kitFigureCell_n0_unknownMessage];
}

MessageText kitFigureCell_n0_unknownMessage {
    code: "unknown";
    text: kitFigureCell_n0_unknownMessage_text;
}

TextRuns kitFigureCell_n0_unknownMessage_text {
    runs: [kitFigureCell_n0_unknownMessage_text_r0];
}

Run kitFigureCell_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitFigureCell_n0_unknownMessage_text_r0_v;
}

Binding kitFigureCell_n0_unknownMessage_text_r0_v {
    expression: "unknownMessage";
    dependencies: ["unknownMessage"];
}
