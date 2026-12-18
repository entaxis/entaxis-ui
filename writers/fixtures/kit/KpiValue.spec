spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The number of a Kpi, large.
kitKpiValue : Component {
    symbol = "KpiValue"
    parameters = [kitKpiValue_p_id]
    slots = [kitKpiValue_s_children]
    body = kitKpiValue_n0
}

kitKpiValue_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiValue_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitKpiValue_n0 : Body {
    form = Element
    element = kitKpiValue_n0_el
}

kitKpiValue_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitKpiValue_n0_id
    text = kitKpiValue_n0_runs
    appearance = kitKpiValue_n0_app
    semantics = kitKpiValue_n0_sem
}

kitKpiValue_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiValue_n0_runs : TextRuns {
    runs = [kitKpiValue_n0_r0]
}

kitKpiValue_n0_r0 : Run {
    form = SlotRef
    slot = kitKpiValue_n0_r0_slot
}

kitKpiValue_n0_r0_slot : SlotRef {
    name = "children"
}

kitKpiValue_n0_app : Appearance {
    variant = kitKpiValue_n0_variant
}

kitKpiValue_n0_variant : TextRuns {
    runs = [kitKpiValue_n0_variant_r0]
}

kitKpiValue_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-value"
}

kitKpiValue_n0_sem : Semantics {
    role = Paragraph
}
