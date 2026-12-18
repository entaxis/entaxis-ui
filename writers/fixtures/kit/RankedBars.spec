spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Label and value pairs as horizontal bars in the order given, each with its value shown, named by its label; a bar is as long as its value's share of the largest value. Its children are RankedBar components.
kitRankedBars : Component {
    symbol = "RankedBars"
    parameters = [kitRankedBars_p_id, kitRankedBars_p_label]
    slots = [kitRankedBars_s_children]
    body = kitRankedBars_n0
}

kitRankedBars_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRankedBars_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitRankedBars_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitRankedBars_n0 : Body {
    form = Element
    element = kitRankedBars_n0_el
}

kitRankedBars_n0_el : Element {
    id = "n0"
    kind = BarList
    anchor = kitRankedBars_n0_id
    appearance = kitRankedBars_n0_app
    semantics = kitRankedBars_n0_sem
    children = [kitRankedBars_n1]
}

kitRankedBars_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRankedBars_n0_app : Appearance {
    variant = kitRankedBars_n0_variant
}

kitRankedBars_n0_variant : TextRuns {
    runs = [kitRankedBars_n0_variant_r0]
}

kitRankedBars_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-bars"
}

kitRankedBars_n0_sem : Semantics {
    label = kitRankedBars_n0_label
}

kitRankedBars_n0_label : TextRuns {
    runs = [kitRankedBars_n0_label_r0]
}

kitRankedBars_n0_label_r0 : Run {
    form = Binding
    binding = kitRankedBars_n0_label_r0_v
}

kitRankedBars_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitRankedBars_n1 : Body {
    form = SlotRef
    slot = kitRankedBars_n1_slot
}

kitRankedBars_n1_slot : SlotRef {
    name = "children"
}
