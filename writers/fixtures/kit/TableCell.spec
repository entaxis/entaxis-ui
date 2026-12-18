spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# A data cell of a TableRow; it holds text, or kit elements such as a badge, a link or a form with its button.
kitTableCell : Component {
    symbol = "TableCell"
    parameters = [kitTableCell_p_id]
    slots = [kitTableCell_s_children]
    body = kitTableCell_n0
}

kitTableCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTableCell_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTableCell_n0 : Body {
    form = Element
    element = kitTableCell_n0_el
}

kitTableCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitTableCell_n0_id
    children = [kitTableCell_n1]
}

kitTableCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTableCell_n1 : Body {
    form = SlotRef
    slot = kitTableCell_n1_slot
}

kitTableCell_n1_slot : SlotRef {
    name = "children"
}
