spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The bar at the top of an application page, its Brand first and its status and details at the end of the row.
kitHeader : Component {
    symbol = "Header"
    parameters = [kitHeader_p_id]
    slots = [kitHeader_s_children]
    body = kitHeader_n0
}

kitHeader_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitHeader_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitHeader_n0 : Body {
    form = Element
    element = kitHeader_n0_el
}

kitHeader_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitHeader_n0_id
    appearance = kitHeader_n0_app
    semantics = kitHeader_n0_sem
    children = [kitHeader_n1]
}

kitHeader_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitHeader_n0_app : Appearance {
    variant = kitHeader_n0_variant
}

kitHeader_n0_variant : TextRuns {
    runs = [kitHeader_n0_variant_r0]
}

kitHeader_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-header"
}

kitHeader_n0_sem : Semantics {
    role = Group
}

kitHeader_n1 : Body {
    form = SlotRef
    slot = kitHeader_n1_slot
}

kitHeader_n1_slot : SlotRef {
    name = "children"
}
