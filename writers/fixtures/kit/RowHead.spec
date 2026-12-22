spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The head of an OpenRow, a title, then a line about it, then badges, on one line; pressing it opens the row. It holds texts and pictures, no link and no control.
kitRowHead : Component {
    symbol = "RowHead"
    parameters = [kitRowHead_p_id]
    slots = [kitRowHead_s_children]
    body = kitRowHead_n0
}

kitRowHead_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRowHead_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitRowHead_n0 : Body {
    form = Element
    element = kitRowHead_n0_el
}

kitRowHead_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitRowHead_n0_id
    appearance = kitRowHead_n0_app
    semantics = kitRowHead_n0_sem
    children = [kitRowHead_n1]
}

kitRowHead_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRowHead_n0_app : Appearance {
    variant = kitRowHead_n0_variant
}

kitRowHead_n0_variant : TextRuns {
    runs = [kitRowHead_n0_variant_r0]
}

kitRowHead_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-row-head"
}

kitRowHead_n0_sem : Semantics {
    role = Group
    control = Summary
}

kitRowHead_n1 : Body {
    form = SlotRef
    slot = kitRowHead_n1_slot
}

kitRowHead_n1_slot : SlotRef {
    name = "children"
}
