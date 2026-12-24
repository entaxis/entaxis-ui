spec 0.3

package computed;

use ui;

// The notes of a board, which its unit reads from a file of data and puts unchanged into a record.
Component notes {
    symbol: "Notes";
    parameters: [notes_p_board];
    body: notes_n0;
}

Parameter notes_p_board {
    name: "board";
    valueType: "board::Board";
}

Body notes_n0 {
    form: ui::BodyForm.Call;
    call: notes_n0_call;
}

Call notes_n0_call {
    component: ui::kit::kitStack;
    arguments: [notes_n0_a_id];
    slots: [notes_n0_children];
}

Argument notes_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "board";
}

SlotFill notes_n0_children {
    slot: "children";
    content: [notes_n1, notes_n2];
}

Body notes_n1 {
    form: ui::BodyForm.Call;
    call: notes_n1_call;
}

Call notes_n1_call {
    component: ui::kit::kitHeading;
    arguments: [notes_n1_a_id];
    slots: [notes_n1_children];
}

Argument notes_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill notes_n1_children {
    slot: "children";
    content: [notes_n1_text];
}

Body notes_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: notes_n1_runs;
}

TextRuns notes_n1_runs {
    runs: [notes_n1_r0];
}

Run notes_n1_r0 {
    form: ui::RunForm.Binding;
    binding: notes_n1_r0_v;
}

Binding notes_n1_r0_v {
    expression: "board.view.name";
    dependencies: ["board.view.name"];
}

Body notes_n2 {
    form: ui::BodyForm.Repeat;
    repeat: notes_n2_repeat;
}

Repeat notes_n2_repeat {
    collection: notes_n2_of;
    item: "note";
    keyBy: ui::RepeatKey.Index;
    body: notes_n3;
}

Binding notes_n2_of {
    expression: "board.view.notes";
    resultType: "List";
    dependencies: ["board.view.notes"];
}

Body notes_n3 {
    form: ui::BodyForm.Call;
    call: notes_n3_call;
}

Call notes_n3_call {
    component: ui::kit::kitParagraph;
    arguments: [notes_n3_a_id];
    slots: [notes_n3_children];
}

Argument notes_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "word";
}

SlotFill notes_n3_children {
    slot: "children";
    content: [notes_n3_text];
}

Body notes_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: notes_n3_runs;
}

TextRuns notes_n3_runs {
    runs: [notes_n3_r0];
}

Run notes_n3_r0 {
    form: ui::RunForm.Binding;
    binding: notes_n3_r0_v;
}

Binding notes_n3_r0_v {
    expression: "note.word";
    dependencies: ["note.word"];
}
