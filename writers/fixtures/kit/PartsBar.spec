spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Label and value pairs as the parts of one bar, each as long as its value's share of the sum of the values; below it the sum before the label, what the parts are parts of, and the parts beside one another, each its label and value, which is what an assistive technology reads. Its children are RingSlice components, as those of a RingChart, which shows the same parts as a ring.
kitPartsBar : Component {
    symbol = "PartsBar"
    parameters = [kitPartsBar_p_id, kitPartsBar_p_label]
    slots = [kitPartsBar_s_children]
    body = kitPartsBar_n0
}

kitPartsBar_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitPartsBar_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitPartsBar_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitPartsBar_n0 : Body {
    form = Element
    element = kitPartsBar_n0_el
}

kitPartsBar_n0_el : Element {
    id = "n0"
    kind = Strip
    anchor = kitPartsBar_n0_id
    appearance = kitPartsBar_n0_app
    semantics = kitPartsBar_n0_sem
    children = [kitPartsBar_n1]
}

kitPartsBar_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitPartsBar_n0_app : Appearance {
    variant = kitPartsBar_n0_variant
}

kitPartsBar_n0_variant : TextRuns {
    runs = [kitPartsBar_n0_variant_r0]
}

kitPartsBar_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-parts-bar"
}

kitPartsBar_n0_sem : Semantics {
    label = kitPartsBar_n0_label
}

kitPartsBar_n0_label : TextRuns {
    runs = [kitPartsBar_n0_label_r0]
}

kitPartsBar_n0_label_r0 : Run {
    form = Binding
    binding = kitPartsBar_n0_label_r0_v
}

kitPartsBar_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitPartsBar_n1 : Body {
    form = SlotRef
    slot = kitPartsBar_n1_slot
}

kitPartsBar_n1_slot : SlotRef {
    name = "children"
}
