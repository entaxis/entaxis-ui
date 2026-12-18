spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# How a Kpi moved, small; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value.
kitKpiTrend : Component {
    symbol = "KpiTrend"
    parameters = [kitKpiTrend_p_id, kitKpiTrend_p_tone, kitKpiTrend_p_tones]
    slots = [kitKpiTrend_s_children]
    body = kitKpiTrend_n0
}

kitKpiTrend_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiTrend_p_tone : Parameter {
    name = "tone"
    valueType = "Value"
    default = "neutral"
}

kitKpiTrend_p_tones : Parameter {
    name = "tones"
    valueType = "Text"
    default = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
}

kitKpiTrend_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitKpiTrend_n0 : Body {
    form = Element
    element = kitKpiTrend_n0_el
}

kitKpiTrend_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitKpiTrend_n0_id
    text = kitKpiTrend_n0_runs
    appearance = kitKpiTrend_n0_app
    semantics = kitKpiTrend_n0_sem
}

kitKpiTrend_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiTrend_n0_runs : TextRuns {
    runs = [kitKpiTrend_n0_r0]
}

kitKpiTrend_n0_r0 : Run {
    form = SlotRef
    slot = kitKpiTrend_n0_r0_slot
}

kitKpiTrend_n0_r0_slot : SlotRef {
    name = "children"
}

kitKpiTrend_n0_app : Appearance {
    variant = kitKpiTrend_n0_variant
    tone = kitKpiTrend_n0_tone
    tones = kitKpiTrend_n0_tones
}

kitKpiTrend_n0_variant : TextRuns {
    runs = [kitKpiTrend_n0_variant_r0]
}

kitKpiTrend_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-trend"
}

kitKpiTrend_n0_tone : TextRuns {
    runs = [kitKpiTrend_n0_tone_r0]
}

kitKpiTrend_n0_tone_r0 : Run {
    form = Binding
    binding = kitKpiTrend_n0_tone_r0_v
}

kitKpiTrend_n0_tone_r0_v : Binding {
    expression = "tone"
    dependencies = ["tone"]
}

kitKpiTrend_n0_tones : TextRuns {
    runs = [kitKpiTrend_n0_tones_r0]
}

kitKpiTrend_n0_tones_r0 : Run {
    form = Binding
    binding = kitKpiTrend_n0_tones_r0_v
}

kitKpiTrend_n0_tones_r0_v : Binding {
    expression = "tones"
    dependencies = ["tones"]
}

kitKpiTrend_n0_sem : Semantics {
    role = Paragraph
}
