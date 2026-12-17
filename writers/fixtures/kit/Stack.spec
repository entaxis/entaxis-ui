spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A vertical stack of checked children in reading order.
kitStack : Component {
    symbol = "Stack"
    parameters = [kitStack_p_id]
    slots = [kitStack_s_children]
    body = kitStack_n0
}

kitStack_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitStack_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitStack_n0 : Body {
    form = Element
    element = kitStack_n0_el
}

kitStack_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitStack_n0_id
    appearance = kitStack_n0_app
    semantics = kitStack_n0_sem
    children = [kitStack_n1]
}

kitStack_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitStack_n0_app : Appearance {
    variant = kitStack_n0_variant
}

kitStack_n0_variant : TextRuns {
    runs = [kitStack_n0_variant_r0]
}

kitStack_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-stack"
}

kitStack_n0_sem : Semantics {
    role = Group
}

kitStack_n1 : Body {
    form = SlotRef
    slot = kitStack_n1_slot
}

kitStack_n1_slot : SlotRef {
    name = "children"
}
