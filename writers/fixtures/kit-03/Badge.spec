spec 0.3

package ui::kit;

use ui;

// A short, visible label in small capitals; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value; with facet, its text is the value its row has for the Filter of that facet.
Component kitBadge {
    symbol: "Badge";
    parameters: [kitBadge_p_id, kitBadge_p_tone, kitBadge_p_tones, kitBadge_p_facet];
    slots: [kitBadge_s_children];
    body: kitBadge_n0;
}

Parameter kitBadge_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitBadge_p_tone {
    name: "tone";
    valueType: "Value";
    default: "neutral";
}

Parameter kitBadge_p_tones {
    name: "tones";
    valueType: "Text";
    default: "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral";
}

Parameter kitBadge_p_facet {
    name: "facet";
    valueType: "Option<Text>";
}

SlotDecl kitBadge_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitBadge_n0 {
    form: ui::BodyForm.Element;
    element: kitBadge_n0_el;
}

Element kitBadge_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitBadge_n0_id;
    text: kitBadge_n0_runs;
    facet: kitBadge_n0_facet;
    appearance: kitBadge_n0_app;
    semantics: kitBadge_n0_sem;
}

Binding kitBadge_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitBadge_n0_runs {
    runs: [kitBadge_n0_r0];
}

Run kitBadge_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitBadge_n0_r0_slot;
}

SlotRef kitBadge_n0_r0_slot {
    name: "children";
}

TextRuns kitBadge_n0_facet {
    runs: [kitBadge_n0_facet_r0];
}

Run kitBadge_n0_facet_r0 {
    form: ui::RunForm.Binding;
    binding: kitBadge_n0_facet_r0_v;
}

Binding kitBadge_n0_facet_r0_v {
    expression: "facet";
    dependencies: ["facet"];
}

Appearance kitBadge_n0_app {
    variant: kitBadge_n0_variant;
    tone: kitBadge_n0_tone;
    tones: kitBadge_n0_tones;
}

TextRuns kitBadge_n0_variant {
    runs: [kitBadge_n0_variant_r0];
}

Run kitBadge_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-badge";
}

TextRuns kitBadge_n0_tone {
    runs: [kitBadge_n0_tone_r0];
}

Run kitBadge_n0_tone_r0 {
    form: ui::RunForm.Binding;
    binding: kitBadge_n0_tone_r0_v;
}

Binding kitBadge_n0_tone_r0_v {
    expression: "tone";
    dependencies: ["tone"];
}

TextRuns kitBadge_n0_tones {
    runs: [kitBadge_n0_tones_r0];
}

Run kitBadge_n0_tones_r0 {
    form: ui::RunForm.Binding;
    binding: kitBadge_n0_tones_r0_v;
}

Binding kitBadge_n0_tones_r0_v {
    expression: "tones";
    dependencies: ["tones"];
}

Semantics kitBadge_n0_sem {
    role: ui::Role.Paragraph;
}
