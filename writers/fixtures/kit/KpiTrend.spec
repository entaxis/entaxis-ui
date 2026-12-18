spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# How a Kpi moved, small; its tone, neutral, ok, warn or error, colors it.
kitKpiTrend : Component {
    symbol = "KpiTrend"
    parameters = [kitKpiTrend_p_id, kitKpiTrend_p_tone]
    slots = [kitKpiTrend_s_children]
    body = kitKpiTrend_n0
}

kitKpiTrend_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiTrend_p_tone : Parameter {
    name = "tone"
    valueType = "Text"
    default = "neutral"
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

kitKpiTrend_n0_sem : Semantics {
    role = Paragraph
}
