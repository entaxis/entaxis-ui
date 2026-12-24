spec 0.3

package ui::kit;

use ui;

// A block of code in its language, its text kept as written; the language names it for a reader or a highlighter. A line wider than the block scrolls in it, by the arrow keys too; label, which may be left out, is its accessible name.
Component kitCode {
    symbol: "Code";
    parameters: [kitCode_p_id, kitCode_p_label, kitCode_p_language];
    slots: [kitCode_s_children];
    body: kitCode_n0;
}

Parameter kitCode_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCode_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitCode_p_language {
    name: "language";
    valueType: "Text";
}

SlotDecl kitCode_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitCode_n0 {
    form: ui::BodyForm.Element;
    element: kitCode_n0_el;
}

Element kitCode_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitCode_n0_id;
    text: kitCode_n0_runs;
    language: kitCode_n0_language;
    semantics: kitCode_n0_sem;
}

Binding kitCode_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitCode_n0_runs {
    runs: [kitCode_n0_r0];
}

Run kitCode_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitCode_n0_r0_slot;
}

SlotRef kitCode_n0_r0_slot {
    name: "children";
}

TextRuns kitCode_n0_language {
    runs: [kitCode_n0_language_r0];
}

Run kitCode_n0_language_r0 {
    form: ui::RunForm.Binding;
    binding: kitCode_n0_language_r0_v;
}

Binding kitCode_n0_language_r0_v {
    expression: "language";
    dependencies: ["language"];
}

Semantics kitCode_n0_sem {
    role: ui::Role.Code;
    label: kitCode_n0_label;
}

TextRuns kitCode_n0_label {
    runs: [kitCode_n0_label_r0];
}

Run kitCode_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCode_n0_label_r0_v;
}

Binding kitCode_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
