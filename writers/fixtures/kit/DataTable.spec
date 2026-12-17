spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, SlotDecl, SlotRef}

# A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. Leading rows of header cells head the columns; a header cell in another row heads its row.
kitDataTable : Component {
    symbol = "DataTable"
    parameters = [kitDataTable_p_id]
    slots = [kitDataTable_s_children]
    body = kitDataTable_n0
}

kitDataTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDataTable_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitDataTable_n0 : Body {
    form = Element
    element = kitDataTable_n0_el
}

kitDataTable_n0_el : Element {
    id = "n0"
    kind = Table
    anchor = kitDataTable_n0_id
    children = [kitDataTable_n1]
}

kitDataTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDataTable_n1 : Body {
    form = SlotRef
    slot = kitDataTable_n1_slot
}

kitDataTable_n1_slot : SlotRef {
    name = "children"
}
