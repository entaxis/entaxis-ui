spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The unit of a Kpi, small and muted beside its number.
kitKpiUnit : Component {
    symbol = "KpiUnit"
    parameters = [kitKpiUnit_p_id]
    slots = [kitKpiUnit_s_children]
    body = kitKpiUnit_n0
}

kitKpiUnit_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiUnit_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitKpiUnit_n0 : Body {
    form = Element
    element = kitKpiUnit_n0_el
}

kitKpiUnit_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitKpiUnit_n0_id
    text = kitKpiUnit_n0_runs
    appearance = kitKpiUnit_n0_app
    semantics = kitKpiUnit_n0_sem
}

kitKpiUnit_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiUnit_n0_runs : TextRuns {
    runs = [kitKpiUnit_n0_r0]
}

kitKpiUnit_n0_r0 : Run {
    form = SlotRef
    slot = kitKpiUnit_n0_r0_slot
}

kitKpiUnit_n0_r0_slot : SlotRef {
    name = "children"
}

kitKpiUnit_n0_app : Appearance {
    variant = kitKpiUnit_n0_variant
}

kitKpiUnit_n0_variant : TextRuns {
    runs = [kitKpiUnit_n0_variant_r0]
}

kitKpiUnit_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-unit"
}

kitKpiUnit_n0_sem : Semantics {
    role = Paragraph
}
