spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# An unordered list; each child is one item, marked by a bullet.
kitBulletList : Component {
    symbol = "BulletList"
    parameters = [kitBulletList_p_id]
    slots = [kitBulletList_s_children]
    body = kitBulletList_n0
}

kitBulletList_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitBulletList_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitBulletList_n0 : Body {
    form = Element
    element = kitBulletList_n0_el
}

kitBulletList_n0_el : Element {
    id = "n0"
    kind = UnorderedList
    anchor = kitBulletList_n0_id
    children = [kitBulletList_n1]
}

kitBulletList_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitBulletList_n1 : Body {
    form = SlotRef
    slot = kitBulletList_n1_slot
}

kitBulletList_n1_slot : SlotRef {
    name = "children"
}
