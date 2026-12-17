spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# One item of a BulletList or a NumberedList.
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
    content = Inline
}

kitItem_n0 : Body {
    form = Element
    element = kitItem_n0_el
}

kitItem_n0_el : Element {
    id = "n0"
    kind = ListItem
    anchor = kitItem_n0_id
    text = kitItem_n0_runs
}

kitItem_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitItem_n0_runs : TextRuns {
    runs = [kitItem_n0_r0]
}

kitItem_n0_r0 : Run {
    form = SlotRef
    slot = kitItem_n0_r0_slot
}

kitItem_n0_r0_slot : SlotRef {
    name = "children"
}
