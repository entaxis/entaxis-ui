spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A labelled collection of rows ruled apart from one another, such as OpenRow components. While it has none it shows emptyMessage in their place.
kitRowList : Component {
    symbol = "RowList"
    parameters = [kitRowList_p_id, kitRowList_p_label, kitRowList_p_emptyMessage]
    slots = [kitRowList_s_children]
    body = kitRowList_n0
}

kitRowList_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRowList_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitRowList_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "No entries"
}

kitRowList_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitRowList_n0 : Body {
    form = Element
    element = kitRowList_n0_el
}

kitRowList_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitRowList_n0_id
    appearance = kitRowList_n0_app
    semantics = kitRowList_n0_sem
    children = [kitRowList_n1]
}

kitRowList_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRowList_n0_app : Appearance {
    variant = kitRowList_n0_variant
}

kitRowList_n0_variant : TextRuns {
    runs = [kitRowList_n0_variant_r0]
}

kitRowList_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-row-list"
}

kitRowList_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitRowList_n0_label
    messages = [kitRowList_n0_emptyMessage]
}

kitRowList_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitRowList_n0_emptyMessage_text
}

kitRowList_n0_emptyMessage_text : TextRuns {
    runs = [kitRowList_n0_emptyMessage_text_r0]
}

kitRowList_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitRowList_n0_emptyMessage_text_r0_v
}

kitRowList_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitRowList_n0_label : TextRuns {
    runs = [kitRowList_n0_label_r0]
}

kitRowList_n0_label_r0 : Run {
    form = Binding
    binding = kitRowList_n0_label_r0_v
}

kitRowList_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitRowList_n1 : Body {
    form = SlotRef
    slot = kitRowList_n1_slot
}

kitRowList_n1_slot : SlotRef {
    name = "children"
}
