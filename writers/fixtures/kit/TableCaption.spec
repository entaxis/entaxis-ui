spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# The title of a DataTable, which names it.
kitTableCaption : Component {
    symbol = "TableCaption"
    parameters = [kitTableCaption_p_id]
    slots = [kitTableCaption_s_children]
    body = kitTableCaption_n0
}

kitTableCaption_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTableCaption_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTableCaption_n0 : Body {
    form = Element
    element = kitTableCaption_n0_el
}

kitTableCaption_n0_el : Element {
    id = "n0"
    kind = Caption
    anchor = kitTableCaption_n0_id
    text = kitTableCaption_n0_runs
}

kitTableCaption_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTableCaption_n0_runs : TextRuns {
    runs = [kitTableCaption_n0_r0]
}

kitTableCaption_n0_r0 : Run {
    form = SlotRef
    slot = kitTableCaption_n0_r0_slot
}

kitTableCaption_n0_r0_slot : SlotRef {
    name = "children"
}
