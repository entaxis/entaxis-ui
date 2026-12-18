spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A row of key figures on one panel, each a Kpi, ruled apart; it wraps on narrow screens.
kitKpiRow : Component {
    symbol = "KpiRow"
    parameters = [kitKpiRow_p_id]
    slots = [kitKpiRow_s_children]
    body = kitKpiRow_n0
}

kitKpiRow_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiRow_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitKpiRow_n0 : Body {
    form = Element
    element = kitKpiRow_n0_el
}

kitKpiRow_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitKpiRow_n0_id
    appearance = kitKpiRow_n0_app
    semantics = kitKpiRow_n0_sem
    children = [kitKpiRow_n1]
}

kitKpiRow_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiRow_n0_app : Appearance {
    variant = kitKpiRow_n0_variant
}

kitKpiRow_n0_variant : TextRuns {
    runs = [kitKpiRow_n0_variant_r0]
}

kitKpiRow_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-row"
}

kitKpiRow_n0_sem : Semantics {
    role = Group
}

kitKpiRow_n1 : Body {
    form = SlotRef
    slot = kitKpiRow_n1_slot
}

kitKpiRow_n1_slot : SlotRef {
    name = "children"
}
