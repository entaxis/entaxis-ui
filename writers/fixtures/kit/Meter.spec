spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A measured value within its known range, such as the share of a quota used, named by its label; the body is its text for a reader without the gauge. low and high bound the low and the high part of the range and optimum is the best value; each may be left out.
kitMeter : Component {
    symbol = "Meter"
    parameters = [kitMeter_p_id, kitMeter_p_label, kitMeter_p_value, kitMeter_p_min, kitMeter_p_max, kitMeter_p_low, kitMeter_p_high, kitMeter_p_optimum]
    slots = [kitMeter_s_children]
    body = kitMeter_n0
}

kitMeter_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitMeter_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitMeter_p_value : Parameter {
    name = "value"
    valueType = "Natural"
}

kitMeter_p_min : Parameter {
    name = "min"
    valueType = "Natural"
}

kitMeter_p_max : Parameter {
    name = "max"
    valueType = "Natural"
}

kitMeter_p_low : Parameter {
    name = "low"
    valueType = "Option<Natural>"
}

kitMeter_p_high : Parameter {
    name = "high"
    valueType = "Option<Natural>"
}

kitMeter_p_optimum : Parameter {
    name = "optimum"
    valueType = "Option<Natural>"
}

kitMeter_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitMeter_n0 : Body {
    form = Element
    element = kitMeter_n0_el
}

kitMeter_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitMeter_n0_id
    text = kitMeter_n0_runs
    value = kitMeter_n0_value
    min = kitMeter_n0_min
    max = kitMeter_n0_max
    low = kitMeter_n0_low
    high = kitMeter_n0_high
    optimum = kitMeter_n0_optimum
    semantics = kitMeter_n0_sem
}

kitMeter_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitMeter_n0_runs : TextRuns {
    runs = [kitMeter_n0_r0]
}

kitMeter_n0_r0 : Run {
    form = SlotRef
    slot = kitMeter_n0_r0_slot
}

kitMeter_n0_r0_slot : SlotRef {
    name = "children"
}

kitMeter_n0_value : TextRuns {
    runs = [kitMeter_n0_value_r0]
}

kitMeter_n0_value_r0 : Run {
    form = Binding
    binding = kitMeter_n0_value_r0_v
}

kitMeter_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitMeter_n0_min : TextRuns {
    runs = [kitMeter_n0_min_r0]
}

kitMeter_n0_min_r0 : Run {
    form = Binding
    binding = kitMeter_n0_min_r0_v
}

kitMeter_n0_min_r0_v : Binding {
    expression = "min"
    dependencies = ["min"]
}

kitMeter_n0_max : TextRuns {
    runs = [kitMeter_n0_max_r0]
}

kitMeter_n0_max_r0 : Run {
    form = Binding
    binding = kitMeter_n0_max_r0_v
}

kitMeter_n0_max_r0_v : Binding {
    expression = "max"
    dependencies = ["max"]
}

kitMeter_n0_low : TextRuns {
    runs = [kitMeter_n0_low_r0]
}

kitMeter_n0_low_r0 : Run {
    form = Binding
    binding = kitMeter_n0_low_r0_v
}

kitMeter_n0_low_r0_v : Binding {
    expression = "low"
    dependencies = ["low"]
}

kitMeter_n0_high : TextRuns {
    runs = [kitMeter_n0_high_r0]
}

kitMeter_n0_high_r0 : Run {
    form = Binding
    binding = kitMeter_n0_high_r0_v
}

kitMeter_n0_high_r0_v : Binding {
    expression = "high"
    dependencies = ["high"]
}

kitMeter_n0_optimum : TextRuns {
    runs = [kitMeter_n0_optimum_r0]
}

kitMeter_n0_optimum_r0 : Run {
    form = Binding
    binding = kitMeter_n0_optimum_r0_v
}

kitMeter_n0_optimum_r0_v : Binding {
    expression = "optimum"
    dependencies = ["optimum"]
}

kitMeter_n0_sem : Semantics {
    role = Meter
    label = kitMeter_n0_label
}

kitMeter_n0_label : TextRuns {
    runs = [kitMeter_n0_label_r0]
}

kitMeter_n0_label_r0 : Run {
    form = Binding
    binding = kitMeter_n0_label_r0_v
}

kitMeter_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
