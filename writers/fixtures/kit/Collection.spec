spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Each child is one entry in reading order. An empty collection remains addressable and shows emptyMessage in the place of its entries, and nothing without one.
kitCollection : Component {
    symbol = "Collection"
    parameters = [kitCollection_p_id, kitCollection_p_label, kitCollection_p_emptyMessage]
    slots = [kitCollection_s_children]
    body = kitCollection_n0
}

kitCollection_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCollection_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitCollection_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Option<Text>"
}

kitCollection_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitCollection_n0 : Body {
    form = Element
    element = kitCollection_n0_el
}

kitCollection_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitCollection_n0_id
    appearance = kitCollection_n0_app
    semantics = kitCollection_n0_sem
    children = [kitCollection_n1]
}

kitCollection_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCollection_n0_app : Appearance {
    variant = kitCollection_n0_variant
}

kitCollection_n0_variant : TextRuns {
    runs = [kitCollection_n0_variant_r0]
}

kitCollection_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-collection"
}

kitCollection_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitCollection_n0_label
    messages = [kitCollection_n0_emptyMessage]
}

kitCollection_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitCollection_n0_emptyMessage_text
}

kitCollection_n0_emptyMessage_text : TextRuns {
    runs = [kitCollection_n0_emptyMessage_text_r0]
}

kitCollection_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitCollection_n0_emptyMessage_text_r0_v
}

kitCollection_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitCollection_n0_label : TextRuns {
    runs = [kitCollection_n0_label_r0]
}

kitCollection_n0_label_r0 : Run {
    form = Binding
    binding = kitCollection_n0_label_r0_v
}

kitCollection_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitCollection_n1 : Body {
    form = SlotRef
    slot = kitCollection_n1_slot
}

kitCollection_n1_slot : SlotRef {
    name = "children"
}
