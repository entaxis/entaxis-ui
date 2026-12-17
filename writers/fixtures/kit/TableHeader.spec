spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A header cell of a TableRow; it heads its column in a row of header cells, else its row.
kitTableHeader : Component {
    symbol = "TableHeader"
    parameters = [kitTableHeader_p_id]
    slots = [kitTableHeader_s_children]
    body = kitTableHeader_n0
}

kitTableHeader_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTableHeader_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTableHeader_n0 : Body {
    form = Element
    element = kitTableHeader_n0_el
}

kitTableHeader_n0_el : Element {
    id = "n0"
    kind = HeaderCell
    anchor = kitTableHeader_n0_id
    text = kitTableHeader_n0_runs
}

kitTableHeader_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTableHeader_n0_runs : TextRuns {
    runs = [kitTableHeader_n0_r0]
}

kitTableHeader_n0_r0 : Run {
    form = SlotRef
    slot = kitTableHeader_n0_r0_slot
}

kitTableHeader_n0_r0_slot : SlotRef {
    name = "children"
}
