spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# An ordered list; each child is one item, numbered in reading order.
kitNumberedList : Component {
    symbol = "NumberedList"
    parameters = [kitNumberedList_p_id]
    slots = [kitNumberedList_s_children]
    body = kitNumberedList_n0
}

kitNumberedList_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitNumberedList_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitNumberedList_n0 : Body {
    form = Element
    element = kitNumberedList_n0_el
}

kitNumberedList_n0_el : Element {
    id = "n0"
    kind = OrderedList
    anchor = kitNumberedList_n0_id
    children = [kitNumberedList_n1]
}

kitNumberedList_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitNumberedList_n1 : Body {
    form = SlotRef
    slot = kitNumberedList_n1_slot
}

kitNumberedList_n1_slot : SlotRef {
    name = "children"
}
