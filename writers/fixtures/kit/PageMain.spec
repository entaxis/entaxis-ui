spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Semantics, SlotDecl, SlotRef}

# The main content of a page, once per page, beside its PageHeader and PageFooter and in no other landmark.
kitPageMain : Component {
    symbol = "PageMain"
    parameters = [kitPageMain_p_id]
    slots = [kitPageMain_s_children]
    body = kitPageMain_n0
}

kitPageMain_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPageMain_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPageMain_n0 : Body {
    form = Element
    element = kitPageMain_n0_el
}

kitPageMain_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitPageMain_n0_id
    semantics = kitPageMain_n0_sem
    children = [kitPageMain_n1]
}

kitPageMain_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPageMain_n0_sem : Semantics {
    role = Main
}

kitPageMain_n1 : Body {
    form = SlotRef
    slot = kitPageMain_n1_slot
}

kitPageMain_n1_slot : SlotRef {
    name = "children"
}
