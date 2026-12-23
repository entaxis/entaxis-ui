spec 0.3

package ui::kit;

use ui;

// A cell of a TableRow with how long something took, at the end of the cell; duration is in milliseconds. One the data does not have shows unknownMessage, never 0.
Component kitDurationCell {
    symbol: "DurationCell";
    parameters: [kitDurationCell_p_id, kitDurationCell_p_duration, kitDurationCell_p_unknownMessage];
    body: kitDurationCell_n0;
}

Parameter kitDurationCell_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDurationCell_p_duration {
    name: "duration";
    valueType: "Option<Natural>";
}

Parameter kitDurationCell_p_unknownMessage {
    name: "unknownMessage";
    valueType: "Text";
    default: "unknown";
}

Body kitDurationCell_n0 {
    form: ui::BodyForm.Element;
    element: kitDurationCell_n0_el;
}

Element kitDurationCell_n0_el {
    id: "n0";
    kind: ui::ElementKind.Cell;
    anchor: kitDurationCell_n0_id;
    duration: kitDurationCell_n0_duration;
    semantics: kitDurationCell_n0_sem;
}

Binding kitDurationCell_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Binding kitDurationCell_n0_duration {
    expression: "duration";
    dependencies: ["duration"];
}

Semantics kitDurationCell_n0_sem {
    messages: [kitDurationCell_n0_unknownMessage];
}

MessageText kitDurationCell_n0_unknownMessage {
    code: "unknown";
    text: kitDurationCell_n0_unknownMessage_text;
}

TextRuns kitDurationCell_n0_unknownMessage_text {
    runs: [kitDurationCell_n0_unknownMessage_text_r0];
}

Run kitDurationCell_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDurationCell_n0_unknownMessage_text_r0_v;
}

Binding kitDurationCell_n0_unknownMessage_text_r0_v {
    expression: "unknownMessage";
    dependencies: ["unknownMessage"];
}
