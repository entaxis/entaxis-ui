spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A labelled collection shown as ruled rows, such as the fields of a type; the first part of each entry stands in a column of the key measure. While it has no row it shows emptyMessage in their place, and nothing without one.
kitFieldTable : Component {
    symbol = "FieldTable"
    parameters = [kitFieldTable_p_id, kitFieldTable_p_label, kitFieldTable_p_emptyMessage]
    slots = [kitFieldTable_s_children]
    body = kitFieldTable_n0
}

kitFieldTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitFieldTable_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitFieldTable_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Option<Text>"
}

kitFieldTable_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitFieldTable_n0 : Body {
    form = Element
    element = kitFieldTable_n0_el
}

kitFieldTable_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitFieldTable_n0_id
    appearance = kitFieldTable_n0_app
    semantics = kitFieldTable_n0_sem
    children = [kitFieldTable_n1]
}

kitFieldTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitFieldTable_n0_app : Appearance {
    variant = kitFieldTable_n0_variant
}

kitFieldTable_n0_variant : TextRuns {
    runs = [kitFieldTable_n0_variant_r0]
}

kitFieldTable_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-rows"
}

kitFieldTable_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitFieldTable_n0_label
    messages = [kitFieldTable_n0_emptyMessage]
}

kitFieldTable_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitFieldTable_n0_emptyMessage_text
}

kitFieldTable_n0_emptyMessage_text : TextRuns {
    runs = [kitFieldTable_n0_emptyMessage_text_r0]
}

kitFieldTable_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitFieldTable_n0_emptyMessage_text_r0_v
}

kitFieldTable_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitFieldTable_n0_label : TextRuns {
    runs = [kitFieldTable_n0_label_r0]
}

kitFieldTable_n0_label_r0 : Run {
    form = Binding
    binding = kitFieldTable_n0_label_r0_v
}

kitFieldTable_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitFieldTable_n1 : Body {
    form = SlotRef
    slot = kitFieldTable_n1_slot
}

kitFieldTable_n1_slot : SlotRef {
    name = "children"
}
