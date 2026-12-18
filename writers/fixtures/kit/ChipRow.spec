spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A labelled collection of chips, such as names or badges, that wrap in a row; each child is one entry in reading order.
kitChipRow : Component {
    symbol = "ChipRow"
    parameters = [kitChipRow_p_id, kitChipRow_p_label]
    slots = [kitChipRow_s_children]
    body = kitChipRow_n0
}

kitChipRow_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitChipRow_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitChipRow_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitChipRow_n0 : Body {
    form = Element
    element = kitChipRow_n0_el
}

kitChipRow_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitChipRow_n0_id
    appearance = kitChipRow_n0_app
    semantics = kitChipRow_n0_sem
    children = [kitChipRow_n1]
}

kitChipRow_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitChipRow_n0_app : Appearance {
    variant = kitChipRow_n0_variant
}

kitChipRow_n0_variant : TextRuns {
    runs = [kitChipRow_n0_variant_r0]
}

kitChipRow_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-chips"
}

kitChipRow_n0_sem : Semantics {
    role = Collection
    control = Collection
    label = kitChipRow_n0_label
}

kitChipRow_n0_label : TextRuns {
    runs = [kitChipRow_n0_label_r0]
}

kitChipRow_n0_label_r0 : Run {
    form = Binding
    binding = kitChipRow_n0_label_r0_v
}

kitChipRow_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitChipRow_n1 : Body {
    form = SlotRef
    slot = kitChipRow_n1_slot
}

kitChipRow_n1_slot : SlotRef {
    name = "children"
}
