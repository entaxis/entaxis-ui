spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# What a Kpi measures, small and muted below its number.
kitKpiLabel : Component {
    symbol = "KpiLabel"
    parameters = [kitKpiLabel_p_id]
    slots = [kitKpiLabel_s_children]
    body = kitKpiLabel_n0
}

kitKpiLabel_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiLabel_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitKpiLabel_n0 : Body {
    form = Element
    element = kitKpiLabel_n0_el
}

kitKpiLabel_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitKpiLabel_n0_id
    text = kitKpiLabel_n0_runs
    appearance = kitKpiLabel_n0_app
    semantics = kitKpiLabel_n0_sem
}

kitKpiLabel_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiLabel_n0_runs : TextRuns {
    runs = [kitKpiLabel_n0_r0]
}

kitKpiLabel_n0_r0 : Run {
    form = SlotRef
    slot = kitKpiLabel_n0_r0_slot
}

kitKpiLabel_n0_r0_slot : SlotRef {
    name = "children"
}

kitKpiLabel_n0_app : Appearance {
    variant = kitKpiLabel_n0_variant
}

kitKpiLabel_n0_variant : TextRuns {
    runs = [kitKpiLabel_n0_variant_r0]
}

kitKpiLabel_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-label"
}

kitKpiLabel_n0_sem : Semantics {
    role = Paragraph
}
