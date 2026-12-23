spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# One item of a BulletList or a NumberedList; it holds text, or kit elements such as a heading, a link or a list of its own.
kitItem : Component {
    symbol = "Item"
    parameters = [kitItem_p_id]
    slots = [kitItem_s_children]
    body = kitItem_n0
}

kitItem_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitItem_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitItem_n0 : Body {
    form = Element
    element = kitItem_n0_el
}

kitItem_n0_el : Element {
    id = "n0"
    kind = ListItem
    anchor = kitItem_n0_id
    children = [kitItem_n1]
}

kitItem_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitItem_n1 : Body {
    form = SlotRef
    slot = kitItem_n1_slot
}

kitItem_n1_slot : SlotRef {
    name = "children"
}
