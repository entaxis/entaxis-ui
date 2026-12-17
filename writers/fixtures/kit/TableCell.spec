spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A data cell of a TableRow.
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
    content = Inline
}

kitTableCell_n0 : Body {
    form = Element
    element = kitTableCell_n0_el
}

kitTableCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitTableCell_n0_id
    text = kitTableCell_n0_runs
}

kitTableCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTableCell_n0_runs : TextRuns {
    runs = [kitTableCell_n0_r0]
}

kitTableCell_n0_r0 : Run {
    form = SlotRef
    slot = kitTableCell_n0_r0_slot
}

kitTableCell_n0_r0_slot : SlotRef {
    name = "children"
}
