spec 0.3

package ui::kit;

use ui;

// One step of a StepTrack, its name above the word of its state. Each tone has a mark of its own shape before the word, so a state shows without its color; tones maps the words of the page to their tones by their text, as it does for a Badge.
Component kitStep {
    symbol: "Step";
    parameters: [kitStep_p_id, kitStep_p_name, kitStep_p_state, kitStep_p_tones];
    body: kitStep_n0;
}

Parameter kitStep_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitStep_p_name {
    name: "name";
    valueType: "Value";
}

Parameter kitStep_p_state {
    name: "state";
    valueType: "Value";
}

Parameter kitStep_p_tones {
    name: "tones";
    valueType: "Text";
    default: "Open=neutral, Running=info, Done=ok, Failed=error, Stopped=warn, *=neutral";
}

Body kitStep_n0 {
    form: ui::BodyForm.Element;
    element: kitStep_n0_el;
}

Element kitStep_n0_el {
    id: "n0";
    kind: ui::ElementKind.ListItem;
    anchor: kitStep_n0_id;
    appearance: kitStep_n0_app;
    children: [kitStep_n1, kitStep_n2];
}

Binding kitStep_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitStep_n0_app {
    variant: kitStep_n0_variant;
}

TextRuns kitStep_n0_variant {
    runs: [kitStep_n0_variant_r0];
}

Run kitStep_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-step";
}

Body kitStep_n1 {
    form: ui::BodyForm.Call;
    call: kitStep_n1_call;
}

Call kitStep_n1_call {
    component: kitLabel;
    arguments: [kitStep_n1_a_id];
    slots: [kitStep_n1_children];
}

Argument kitStep_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill kitStep_n1_children {
    slot: "children";
    content: [kitStep_n1_text];
}

Body kitStep_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: kitStep_n1_runs;
}

TextRuns kitStep_n1_runs {
    runs: [kitStep_n1_r0];
}

Run kitStep_n1_r0 {
    form: ui::RunForm.Binding;
    binding: kitStep_n1_r0_v;
}

Binding kitStep_n1_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Body kitStep_n2 {
    form: ui::BodyForm.Call;
    call: kitStep_n2_call;
}

Call kitStep_n2_call {
    component: kitBadge;
    arguments: [kitStep_n2_a_id, kitStep_n2_a_tone, kitStep_n2_a_tones];
    slots: [kitStep_n2_children];
}

Argument kitStep_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state";
}

Argument kitStep_n2_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: kitStep_n2_a_tone_v;
}

Binding kitStep_n2_a_tone_v {
    expression: "state";
    dependencies: ["state"];
}

Argument kitStep_n2_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Binding;
    value: kitStep_n2_a_tones_v;
}

Binding kitStep_n2_a_tones_v {
    expression: "tones";
    dependencies: ["tones"];
}

SlotFill kitStep_n2_children {
    slot: "children";
    content: [kitStep_n2_text];
}

Body kitStep_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: kitStep_n2_runs;
}

TextRuns kitStep_n2_runs {
    runs: [kitStep_n2_r0];
}

Run kitStep_n2_r0 {
    form: ui::RunForm.Binding;
    binding: kitStep_n2_r0_v;
}

Binding kitStep_n2_r0_v {
    expression: "state";
    dependencies: ["state"];
}
