spec 0.3

package ui::kit;

use ui;

// One part of a RingChart; the body is its label and value its value, shown at the end of its row; its tone, neutral, ok, info, warn or error, colors its arc and its dot; with tones, tone is a value of any kind that tones maps to its tone by its text, the entry * giving the tone of any other value.
Component kitRingSlice {
    symbol: "RingSlice";
    parameters: [kitRingSlice_p_id, kitRingSlice_p_value, kitRingSlice_p_tone, kitRingSlice_p_tones];
    slots: [kitRingSlice_s_children];
    body: kitRingSlice_n0;
}

Parameter kitRingSlice_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRingSlice_p_value {
    name: "value";
    valueType: "Natural";
}

Parameter kitRingSlice_p_tone {
    name: "tone";
    valueType: "Value";
    default: "neutral";
}

Parameter kitRingSlice_p_tones {
    name: "tones";
    valueType: "Text";
    default: "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral";
}

SlotDecl kitRingSlice_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitRingSlice_n0 {
    form: ui::BodyForm.Element;
    element: kitRingSlice_n0_el;
}

Element kitRingSlice_n0_el {
    id: "n0";
    kind: ui::ElementKind.RingPart;
    anchor: kitRingSlice_n0_id;
    text: kitRingSlice_n0_runs;
    value: kitRingSlice_n0_value;
    appearance: kitRingSlice_n0_app;
}

Binding kitRingSlice_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitRingSlice_n0_runs {
    runs: [kitRingSlice_n0_r0];
}

Run kitRingSlice_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitRingSlice_n0_r0_slot;
}

SlotRef kitRingSlice_n0_r0_slot {
    name: "children";
}

TextRuns kitRingSlice_n0_value {
    runs: [kitRingSlice_n0_value_r0];
}

Run kitRingSlice_n0_value_r0 {
    form: ui::RunForm.Binding;
    binding: kitRingSlice_n0_value_r0_v;
}

Binding kitRingSlice_n0_value_r0_v {
    expression: "value";
    dependencies: ["value"];
}

Appearance kitRingSlice_n0_app {
    tone: kitRingSlice_n0_tone;
    tones: kitRingSlice_n0_tones;
}

TextRuns kitRingSlice_n0_tone {
    runs: [kitRingSlice_n0_tone_r0];
}

Run kitRingSlice_n0_tone_r0 {
    form: ui::RunForm.Binding;
    binding: kitRingSlice_n0_tone_r0_v;
}

Binding kitRingSlice_n0_tone_r0_v {
    expression: "tone";
    dependencies: ["tone"];
}

TextRuns kitRingSlice_n0_tones {
    runs: [kitRingSlice_n0_tones_r0];
}

Run kitRingSlice_n0_tones_r0 {
    form: ui::RunForm.Binding;
    binding: kitRingSlice_n0_tones_r0_v;
}

Binding kitRingSlice_n0_tones_r0_v {
    expression: "tones";
    dependencies: ["tones"];
}
