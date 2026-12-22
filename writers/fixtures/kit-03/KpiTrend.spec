spec 0.3

package ui::kit;

use ui;

// How a Kpi moved, small; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value.
Component kitKpiTrend {
    symbol: "KpiTrend";
    parameters: [kitKpiTrend_p_id, kitKpiTrend_p_tone, kitKpiTrend_p_tones];
    slots: [kitKpiTrend_s_children];
    body: kitKpiTrend_n0;
}

Parameter kitKpiTrend_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitKpiTrend_p_tone {
    name: "tone";
    valueType: "Value";
    default: "neutral";
}

Parameter kitKpiTrend_p_tones {
    name: "tones";
    valueType: "Text";
    default: "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral";
}

SlotDecl kitKpiTrend_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitKpiTrend_n0 {
    form: ui::BodyForm.Element;
    element: kitKpiTrend_n0_el;
}

Element kitKpiTrend_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitKpiTrend_n0_id;
    text: kitKpiTrend_n0_runs;
    appearance: kitKpiTrend_n0_app;
    semantics: kitKpiTrend_n0_sem;
}

Binding kitKpiTrend_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitKpiTrend_n0_runs {
    runs: [kitKpiTrend_n0_r0];
}

Run kitKpiTrend_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitKpiTrend_n0_r0_slot;
}

SlotRef kitKpiTrend_n0_r0_slot {
    name: "children";
}

Appearance kitKpiTrend_n0_app {
    variant: kitKpiTrend_n0_variant;
    tone: kitKpiTrend_n0_tone;
    tones: kitKpiTrend_n0_tones;
}

TextRuns kitKpiTrend_n0_variant {
    runs: [kitKpiTrend_n0_variant_r0];
}

Run kitKpiTrend_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-kpi-trend";
}

TextRuns kitKpiTrend_n0_tone {
    runs: [kitKpiTrend_n0_tone_r0];
}

Run kitKpiTrend_n0_tone_r0 {
    form: ui::RunForm.Binding;
    binding: kitKpiTrend_n0_tone_r0_v;
}

Binding kitKpiTrend_n0_tone_r0_v {
    expression: "tone";
    dependencies: ["tone"];
}

TextRuns kitKpiTrend_n0_tones {
    runs: [kitKpiTrend_n0_tones_r0];
}

Run kitKpiTrend_n0_tones_r0 {
    form: ui::RunForm.Binding;
    binding: kitKpiTrend_n0_tones_r0_v;
}

Binding kitKpiTrend_n0_tones_r0_v {
    expression: "tones";
    dependencies: ["tones"];
}

Semantics kitKpiTrend_n0_sem {
    role: ui::Role.Paragraph;
}
