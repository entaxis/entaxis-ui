spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A row a person opens; its first part is the RowHead, which always shows, and the rest shows while the row is open. With opened true it is open at first.
kitOpenRow : Component {
    symbol = "OpenRow"
    parameters = [kitOpenRow_p_id, kitOpenRow_p_opened]
    slots = [kitOpenRow_s_children]
    body = kitOpenRow_n0
}

kitOpenRow_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitOpenRow_p_opened : Parameter {
    name = "opened"
    valueType = "Option<Bool>"
}

kitOpenRow_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitOpenRow_n0 : Body {
    form = Element
    element = kitOpenRow_n0_el
}

kitOpenRow_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitOpenRow_n0_id
    opened = kitOpenRow_n0_opened
    appearance = kitOpenRow_n0_app
    semantics = kitOpenRow_n0_sem
    children = [kitOpenRow_n1]
}

kitOpenRow_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitOpenRow_n0_opened : Binding {
    expression = "opened"
    dependencies = ["opened"]
}

kitOpenRow_n0_app : Appearance {
    variant = kitOpenRow_n0_variant
}

kitOpenRow_n0_variant : TextRuns {
    runs = [kitOpenRow_n0_variant_r0]
}

kitOpenRow_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-open-row"
}

kitOpenRow_n0_sem : Semantics {
    role = Group
    control = Disclosure
}

kitOpenRow_n1 : Body {
    form = SlotRef
    slot = kitOpenRow_n1_slot
}

kitOpenRow_n1_slot : SlotRef {
    name = "children"
}
