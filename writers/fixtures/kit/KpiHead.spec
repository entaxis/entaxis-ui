spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The head of a Kpi, an icon and the KpiLabel on one line above its value.
kitKpiHead : Component {
    symbol = "KpiHead"
    parameters = [kitKpiHead_p_id]
    slots = [kitKpiHead_s_children]
    body = kitKpiHead_n0
}

kitKpiHead_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitKpiHead_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitKpiHead_n0 : Body {
    form = Element
    element = kitKpiHead_n0_el
}

kitKpiHead_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitKpiHead_n0_id
    appearance = kitKpiHead_n0_app
    semantics = kitKpiHead_n0_sem
    children = [kitKpiHead_n1]
}

kitKpiHead_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitKpiHead_n0_app : Appearance {
    variant = kitKpiHead_n0_variant
}

kitKpiHead_n0_variant : TextRuns {
    runs = [kitKpiHead_n0_variant_r0]
}

kitKpiHead_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-kpi-head"
}

kitKpiHead_n0_sem : Semantics {
    role = Group
}

kitKpiHead_n1 : Body {
    form = SlotRef
    slot = kitKpiHead_n1_slot
}

kitKpiHead_n1_slot : SlotRef {
    name = "children"
}
