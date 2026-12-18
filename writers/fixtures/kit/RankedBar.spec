spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# One bar of RankedBars; the body is its label and value its value, shown beside the bar.
kitRankedBar : Component {
    symbol = "RankedBar"
    parameters = [kitRankedBar_p_id, kitRankedBar_p_value]
    slots = [kitRankedBar_s_children]
    body = kitRankedBar_n0
}

kitRankedBar_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRankedBar_p_value : Parameter {
    name = "value"
    valueType = "Natural"
}

kitRankedBar_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitRankedBar_n0 : Body {
    form = Element
    element = kitRankedBar_n0_el
}

kitRankedBar_n0_el : Element {
    id = "n0"
    kind = Bar
    anchor = kitRankedBar_n0_id
    text = kitRankedBar_n0_runs
    value = kitRankedBar_n0_value
}

kitRankedBar_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRankedBar_n0_runs : TextRuns {
    runs = [kitRankedBar_n0_r0]
}

kitRankedBar_n0_r0 : Run {
    form = SlotRef
    slot = kitRankedBar_n0_r0_slot
}

kitRankedBar_n0_r0_slot : SlotRef {
    name = "children"
}

kitRankedBar_n0_value : TextRuns {
    runs = [kitRankedBar_n0_value_r0]
}

kitRankedBar_n0_value_r0 : Run {
    form = Binding
    binding = kitRankedBar_n0_value_r0_v
}

kitRankedBar_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}
