spec 0.3

package ui::kit;

use ui;

// A cell of one of the last rows of a DataTable with the largest of the numbers or durations of its column in the rows that show, for what does not add up, such as a level. largestMessage stands below it, so that nobody reads it as a sum, and missingMessage, filled with how many of them are unknown; without a known one it shows unknownMessage.
Component kitLargestCell {
    symbol: "LargestCell";
    parameters: [kitLargestCell_p_id, kitLargestCell_p_unit, kitLargestCell_p_digits, kitLargestCell_p_unknownMessage, kitLargestCell_p_missingMessage, kitLargestCell_p_largestMessage];
    body: kitLargestCell_n0;
}

Parameter kitLargestCell_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitLargestCell_p_unit {
    name: "unit";
    valueType: "Option<Text>";
}

Parameter kitLargestCell_p_digits {
    name: "digits";
    valueType: "Option<Natural>";
}

Parameter kitLargestCell_p_unknownMessage {
    name: "unknownMessage";
    valueType: "Text";
    default: "unknown";
}

Parameter kitLargestCell_p_missingMessage {
    name: "missingMessage";
    valueType: "Text";
    default: "{missing} unknown";
}

Parameter kitLargestCell_p_largestMessage {
    name: "largestMessage";
    valueType: "Text";
    default: "largest";
}

Body kitLargestCell_n0 {
    form: ui::BodyForm.Element;
    element: kitLargestCell_n0_el;
}

Element kitLargestCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitLargestCell_n0_id;
    unit: kitLargestCell_n0_unit;
    total: ui::Total.Largest;
    digits: kitLargestCell_n0_digits;
    semantics: kitLargestCell_n0_sem;
}

Binding kitLargestCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitLargestCell_n0_unit {
    runs: [kitLargestCell_n0_unit_r0];
}

Run kitLargestCell_n0_unit_r0 {
    form: ui::RunForm.Binding;
    binding: kitLargestCell_n0_unit_r0_v;
}

Binding kitLargestCell_n0_unit_r0_v {
    expression: "unit";
    dependencies: ["unit"];
}

Binding kitLargestCell_n0_digits {
    expression: "digits";
    dependencies: ["digits"];
}

Semantics kitLargestCell_n0_sem {
    messages: [kitLargestCell_n0_unknownMessage, kitLargestCell_n0_missingMessage, kitLargestCell_n0_largestMessage];
}

MessageText kitLargestCell_n0_unknownMessage {
    code: "unknown";
    text: kitLargestCell_n0_unknownMessage_text;
}

TextRuns kitLargestCell_n0_unknownMessage_text {
    runs: [kitLargestCell_n0_unknownMessage_text_r0];
}

Run kitLargestCell_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitLargestCell_n0_unknownMessage_text_r0_v;
}

Binding kitLargestCell_n0_unknownMessage_text_r0_v {
    expression: "unknownMessage";
    dependencies: ["unknownMessage"];
}

MessageText kitLargestCell_n0_missingMessage {
    code: "missing";
    text: kitLargestCell_n0_missingMessage_text;
}

TextRuns kitLargestCell_n0_missingMessage_text {
    runs: [kitLargestCell_n0_missingMessage_text_r0];
}

Run kitLargestCell_n0_missingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitLargestCell_n0_missingMessage_text_r0_v;
}

Binding kitLargestCell_n0_missingMessage_text_r0_v {
    expression: "missingMessage";
    dependencies: ["missingMessage"];
}

MessageText kitLargestCell_n0_largestMessage {
    code: "largest";
    text: kitLargestCell_n0_largestMessage_text;
}

TextRuns kitLargestCell_n0_largestMessage_text {
    runs: [kitLargestCell_n0_largestMessage_text_r0];
}

Run kitLargestCell_n0_largestMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitLargestCell_n0_largestMessage_text_r0_v;
}

Binding kitLargestCell_n0_largestMessage_text_r0_v {
    expression: "largestMessage";
    dependencies: ["largestMessage"];
}
