spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Label and value pairs as the parts of a ring, each an arc as long as its value's share of the sum of the values, which stands in the middle over the label, what the parts are parts of; below it the parts as rows of label and value, which is what an assistive technology reads. Its children are RingSlice components.
kitRingChart : Component {
    symbol = "RingChart"
    parameters = [kitRingChart_p_id, kitRingChart_p_label]
    slots = [kitRingChart_s_children]
    body = kitRingChart_n0
}

kitRingChart_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRingChart_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitRingChart_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitRingChart_n0 : Body {
    form = Element
    element = kitRingChart_n0_el
}

kitRingChart_n0_el : Element {
    id = "n0"
    kind = Ring
    anchor = kitRingChart_n0_id
    appearance = kitRingChart_n0_app
    semantics = kitRingChart_n0_sem
    children = [kitRingChart_n1]
}

kitRingChart_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRingChart_n0_app : Appearance {
    variant = kitRingChart_n0_variant
}

kitRingChart_n0_variant : TextRuns {
    runs = [kitRingChart_n0_variant_r0]
}

kitRingChart_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-ring"
}

kitRingChart_n0_sem : Semantics {
    label = kitRingChart_n0_label
}

kitRingChart_n0_label : TextRuns {
    runs = [kitRingChart_n0_label_r0]
}

kitRingChart_n0_label_r0 : Run {
    form = Binding
    binding = kitRingChart_n0_label_r0_v
}

kitRingChart_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitRingChart_n1 : Body {
    form = SlotRef
    slot = kitRingChart_n1_slot
}

kitRingChart_n1_slot : SlotRef {
    name = "children"
}
