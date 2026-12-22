spec 0.3

package ui::kit;

use ui;

// One line a run in the page wrote, as code; stream, the line's stream, tones it, standard error as an error and the host's channel as a warning.
Component kitRunLine {
    symbol: "RunLine";
    parameters: [kitRunLine_p_id, kitRunLine_p_stream];
    slots: [kitRunLine_s_children];
    body: kitRunLine_n0;
}

Parameter kitRunLine_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRunLine_p_stream {
    name: "stream";
    valueType: "Value";
    default: "Stdout";
}

SlotDecl kitRunLine_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitRunLine_n0 {
    form: ui::BodyForm.Element;
    element: kitRunLine_n0_el;
}

Element kitRunLine_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitRunLine_n0_id;
    text: kitRunLine_n0_runs;
    appearance: kitRunLine_n0_app;
    semantics: kitRunLine_n0_sem;
}

Binding kitRunLine_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitRunLine_n0_runs {
    runs: [kitRunLine_n0_r0];
}

Run kitRunLine_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitRunLine_n0_r0_slot;
}

SlotRef kitRunLine_n0_r0_slot {
    name: "children";
}

Appearance kitRunLine_n0_app {
    variant: kitRunLine_n0_variant;
    tone: kitRunLine_n0_tone;
    tones: kitRunLine_n0_tones;
}

TextRuns kitRunLine_n0_variant {
    runs: [kitRunLine_n0_variant_r0];
}

Run kitRunLine_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-run-line";
}

TextRuns kitRunLine_n0_tone {
    runs: [kitRunLine_n0_tone_r0];
}

Run kitRunLine_n0_tone_r0 {
    form: ui::RunForm.Binding;
    binding: kitRunLine_n0_tone_r0_v;
}

Binding kitRunLine_n0_tone_r0_v {
    expression: "stream";
    dependencies: ["stream"];
}

TextRuns kitRunLine_n0_tones {
    runs: [kitRunLine_n0_tones_r0];
}

Run kitRunLine_n0_tones_r0 {
    form: ui::RunForm.Literal;
    literal: "Stderr=error, Channel=warn, *=neutral";
}

Semantics kitRunLine_n0_sem {
    role: ui::Role.Code;
}
