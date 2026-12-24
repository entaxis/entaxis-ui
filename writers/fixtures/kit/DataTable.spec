spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. The caption names it, or label where it has none; its rows scroll in it, by the arrow keys too. Leading rows of header cells head the columns; a header cell in another row heads its row. While it has no other row it shows emptyMessage in their place.
kitDataTable : Component {
    symbol = "DataTable"
    parameters = [kitDataTable_p_id, kitDataTable_p_label, kitDataTable_p_emptyMessage]
    slots = [kitDataTable_s_children]
    body = kitDataTable_n0
}

kitDataTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDataTable_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitDataTable_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "No entries"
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
    semantics = kitDataTable_n0_sem
    children = [kitDataTable_n1]
}

kitDataTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDataTable_n0_sem : Semantics {
    label = kitDataTable_n0_label
    messages = [kitDataTable_n0_emptyMessage]
}

kitDataTable_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitDataTable_n0_emptyMessage_text
}

kitDataTable_n0_emptyMessage_text : TextRuns {
    runs = [kitDataTable_n0_emptyMessage_text_r0]
}

kitDataTable_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitDataTable_n0_emptyMessage_text_r0_v
}

kitDataTable_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitDataTable_n0_label : TextRuns {
    runs = [kitDataTable_n0_label_r0]
}

kitDataTable_n0_label_r0 : Run {
    form = Binding
    binding = kitDataTable_n0_label_r0_v
}

kitDataTable_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitDataTable_n1 : Body {
    form = SlotRef
    slot = kitDataTable_n1_slot
}

kitDataTable_n1_slot : SlotRef {
    name = "children"
}
