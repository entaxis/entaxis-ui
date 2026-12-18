spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A labelled collection of cards in columns, as many as the width holds and one on a narrow screen; each child is one entry in reading order.
kitCardGrid : Component {
    symbol = "CardGrid"
    parameters = [kitCardGrid_p_id, kitCardGrid_p_label]
    slots = [kitCardGrid_s_children]
    body = kitCardGrid_n0
}

kitCardGrid_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCardGrid_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitCardGrid_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitCardGrid_n0 : Body {
    form = Element
    element = kitCardGrid_n0_el
}

kitCardGrid_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitCardGrid_n0_id
    appearance = kitCardGrid_n0_app
    semantics = kitCardGrid_n0_sem
    children = [kitCardGrid_n1]
}

kitCardGrid_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCardGrid_n0_app : Appearance {
    variant = kitCardGrid_n0_variant
}

kitCardGrid_n0_variant : TextRuns {
    runs = [kitCardGrid_n0_variant_r0]
}

kitCardGrid_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-card-grid"
}

kitCardGrid_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitCardGrid_n0_label
}

kitCardGrid_n0_label : TextRuns {
    runs = [kitCardGrid_n0_label_r0]
}

kitCardGrid_n0_label_r0 : Run {
    form = Binding
    binding = kitCardGrid_n0_label_r0_v
}

kitCardGrid_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitCardGrid_n1 : Body {
    form = SlotRef
    slot = kitCardGrid_n1_slot
}

kitCardGrid_n1_slot : SlotRef {
    name = "children"
}
