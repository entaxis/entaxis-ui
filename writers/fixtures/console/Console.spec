spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The console of a service model, one tab per service type.
console : Component {
    symbol = "Console"
    parameters = [console_p_service]
    body = console_n0
}

console_p_service : Parameter {
    name = "service"
    valueType = "ui::Service"
}

console_n0 : Body {
    form = Call
    call = console_n0_call
}

console_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [console_n0_a_id]
    slots = [console_n0_children]
}

console_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "console"
}

console_n0_children : SlotFill {
    slot = "children"
    content = [console_n1, console_n2]
}

console_n1 : Body {
    form = Call
    call = console_n1_call
}

console_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [console_n1_a_id]
    slots = [console_n1_children]
}

console_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

console_n1_children : SlotFill {
    slot = "children"
    content = [console_n1_text]
}

console_n1_text : Body {
    form = TextRuns
    runs = console_n1_runs
}

console_n1_runs : TextRuns {
    runs = [console_n1_r0]
}

console_n1_r0 : Run {
    form = Literal
    literal = "Service console"
}

console_n2 : Body {
    form = Call
    call = console_n2_call
}

console_n2_call : Call {
    component = ui::kit::kitTabs
    arguments = [console_n2_a_id, console_n2_a_label]
    slots = [console_n2_children]
}

console_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "types"
}

console_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Service types"
}

console_n2_children : SlotFill {
    slot = "children"
    content = [console_n3]
}

console_n3 : Body {
    form = Repeat
    repeat = console_n3_repeat
}

console_n3_repeat : Repeat {
    collection = console_n3_of
    item = "type"
    key = console_n4_key
    body = console_n4
}

console_n3_of : Binding {
    expression = "service.types"
    resultType = "List"
    dependencies = ["service.types"]
}

console_n4_key : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

console_n4 : Body {
    form = Call
    call = console_n4_call
}

console_n4_call : Call {
    component = ui::kit::kitTab
    arguments = [console_n4_a_id, console_n4_a_label]
    slots = [console_n4_children]
}

console_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

console_n4_a_label : Argument {
    parameter = "label"
    form = Binding
    value = console_n4_a_label_v
}

console_n4_a_label_v : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

console_n4_children : SlotFill {
    slot = "children"
    content = [console_n5]
}

console_n5 : Body {
    form = Call
    call = console_n5_call
}

console_n5_call : Call {
    component = typeScreen
    arguments = [console_n5_a_type]
}

console_n5_a_type : Argument {
    parameter = "type"
    form = Binding
    value = console_n5_a_type_v
}

console_n5_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}
