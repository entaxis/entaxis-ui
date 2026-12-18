spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A labelled collection whose entries wrap in a row, such as names or badges; each child is one entry in reading order.
kitTagList : Component {
    symbol = "TagList"
    parameters = [kitTagList_p_id, kitTagList_p_label]
    slots = [kitTagList_s_children]
    body = kitTagList_n0
}

kitTagList_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTagList_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTagList_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitTagList_n0 : Body {
    form = Element
    element = kitTagList_n0_el
}

kitTagList_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitTagList_n0_id
    appearance = kitTagList_n0_app
    semantics = kitTagList_n0_sem
    children = [kitTagList_n1]
}

kitTagList_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTagList_n0_app : Appearance {
    variant = kitTagList_n0_variant
}

kitTagList_n0_variant : TextRuns {
    runs = [kitTagList_n0_variant_r0]
}

kitTagList_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-tags"
}

kitTagList_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitTagList_n0_label
}

kitTagList_n0_label : TextRuns {
    runs = [kitTagList_n0_label_r0]
}

kitTagList_n0_label_r0 : Run {
    form = Binding
    binding = kitTagList_n0_label_r0_v
}

kitTagList_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitTagList_n1 : Body {
    form = SlotRef
    slot = kitTagList_n1_slot
}

kitTagList_n1_slot : SlotRef {
    name = "children"
}
