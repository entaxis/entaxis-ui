spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# One key figure of a KpiRow, its KpiValue and optional KpiUnit on one line, then its KpiLabel, an optional KpiTrend and an optional KpiLine, its past behind the number.
kitKpi : Component {
    symbol = "Kpi"
    parameters = [kitKpi_p_id]
    slots = [kitKpi_s_children]
    body = kitKpi_n0
}

kitKpi_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpi_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitKpi_n0 : Body {
    form = Element
    element = kitKpi_n0_el
}

kitKpi_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitKpi_n0_id
    appearance = kitKpi_n0_app
    semantics = kitKpi_n0_sem
    children = [kitKpi_n1]
}

kitKpi_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpi_n0_app : Appearance {
    variant = kitKpi_n0_variant
}

kitKpi_n0_variant : TextRuns {
    runs = [kitKpi_n0_variant_r0]
}

kitKpi_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi"
}

kitKpi_n0_sem : Semantics {
    role = Group
}

kitKpi_n1 : Body {
    form = SlotRef
    slot = kitKpi_n1_slot
}

kitKpi_n1_slot : SlotRef {
    name = "children"
}
