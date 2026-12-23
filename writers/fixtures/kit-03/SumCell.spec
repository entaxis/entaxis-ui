spec 0.3

package ui::kit;

use ui;

// A cell of one of the last rows of a DataTable with the sum of the numbers or durations of its column in the rows that show. missingMessage stands beside it, filled with how many of them are unknown; without a known one it shows unknownMessage. The row hides while the table shows no other row.
Component kitSumCell {
    symbol: "SumCell";
    parameters: [kitSumCell_p_id, kitSumCell_p_unit, kitSumCell_p_digits, kitSumCell_p_unknownMessage, kitSumCell_p_missingMessage];
    body: kitSumCell_n0;
}

Parameter kitSumCell_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitSumCell_p_unit {
    name: "unit";
    valueType: "Option<Text>";
}

Parameter kitSumCell_p_digits {
    name: "digits";
    valueType: "Option<Natural>";
}

Parameter kitSumCell_p_unknownMessage {
    name: "unknownMessage";
    valueType: "Text";
    default: "unknown";
}

Parameter kitSumCell_p_missingMessage {
    name: "missingMessage";
    valueType: "Text";
    default: "{missing} unknown";
}

Body kitSumCell_n0 {
    form: ui::BodyForm.Element;
    element: kitSumCell_n0_el;
}

Element kitSumCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitSumCell_n0_id;
    unit: kitSumCell_n0_unit;
    total: ui::Total.Sum;
    digits: kitSumCell_n0_digits;
    semantics: kitSumCell_n0_sem;
}

Binding kitSumCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitSumCell_n0_unit {
    runs: [kitSumCell_n0_unit_r0];
}

Run kitSumCell_n0_unit_r0 {
    form: ui::RunForm.Binding;
    binding: kitSumCell_n0_unit_r0_v;
}

Binding kitSumCell_n0_unit_r0_v {
    expression: "unit";
    dependencies: ["unit"];
}

Binding kitSumCell_n0_digits {
    expression: "digits";
    dependencies: ["digits"];
}

Semantics kitSumCell_n0_sem {
    messages: [kitSumCell_n0_unknownMessage, kitSumCell_n0_missingMessage];
}

MessageText kitSumCell_n0_unknownMessage {
    code: "unknown";
    text: kitSumCell_n0_unknownMessage_text;
}

TextRuns kitSumCell_n0_unknownMessage_text {
    runs: [kitSumCell_n0_unknownMessage_text_r0];
}

Run kitSumCell_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitSumCell_n0_unknownMessage_text_r0_v;
}

Binding kitSumCell_n0_unknownMessage_text_r0_v {
    expression: "unknownMessage";
    dependencies: ["unknownMessage"];
}

MessageText kitSumCell_n0_missingMessage {
    code: "missing";
    text: kitSumCell_n0_missingMessage_text;
}

TextRuns kitSumCell_n0_missingMessage_text {
    runs: [kitSumCell_n0_missingMessage_text_r0];
}

Run kitSumCell_n0_missingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitSumCell_n0_missingMessage_text_r0_v;
}

Binding kitSumCell_n0_missingMessage_text_r0_v {
    expression: "missingMessage";
    dependencies: ["missingMessage"];
}
