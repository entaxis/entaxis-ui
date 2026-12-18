spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The console of a service model in an application frame, its banner with its brand and a note, then its main content, one segment per service type.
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
    component = ui::kit::kitAppShell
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
    content = [console_n1, console_n4]
}

console_n1 : Body {
    form = Call
    call = console_n1_call
}

console_n1_call : Call {
    component = ui::kit::kitPageHeader
    arguments = [console_n1_a_id]
    slots = [console_n1_children]
}

console_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "header"
}

console_n1_children : SlotFill {
    slot = "children"
    content = [console_n2, console_n3]
}

console_n2 : Body {
    form = Call
    call = console_n2_call
}

console_n2_call : Call {
    component = ui::kit::kitBrand
    arguments = [console_n2_a_id]
    slots = [console_n2_children]
}

console_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

console_n2_children : SlotFill {
    slot = "children"
    content = [console_n2_text]
}

console_n2_text : Body {
    form = TextRuns
    runs = console_n2_runs
}

console_n2_runs : TextRuns {
    runs = [console_n2_r0]
}

console_n2_r0 : Run {
    form = Literal
    literal = "Service console"
}

console_n3 : Body {
    form = Call
    call = console_n3_call
}

console_n3_call : Call {
    component = ui::kit::kitLabel
    arguments = [console_n3_a_id]
    slots = [console_n3_children]
}

console_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "source"
}

console_n3_children : SlotFill {
    slot = "children"
    content = [console_n3_text]
}

console_n3_text : Body {
    form = TextRuns
    runs = console_n3_runs
}

console_n3_runs : TextRuns {
    runs = [console_n3_r0]
}

console_n3_r0 : Run {
    form = Literal
    literal = "Generated from the service model"
}

console_n4 : Body {
    form = Call
    call = console_n4_call
}

console_n4_call : Call {
    component = ui::kit::kitPageMain
    arguments = [console_n4_a_id]
    slots = [console_n4_children]
}

console_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "main"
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
    component = ui::kit::kitSegmentedTabs
    arguments = [console_n5_a_id, console_n5_a_label]
    slots = [console_n5_children]
}

console_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "types"
}

console_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Service types"
}

console_n5_children : SlotFill {
    slot = "children"
    content = [console_n6]
}

console_n6 : Body {
    form = Repeat
    repeat = console_n6_repeat
}

console_n6_repeat : Repeat {
    collection = console_n6_of
    item = "type"
    key = console_n7_key
    body = console_n7
}

console_n6_of : Binding {
    expression = "service.types"
    resultType = "List"
    dependencies = ["service.types"]
}

console_n7_key : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

console_n7 : Body {
    form = Call
    call = console_n7_call
}

console_n7_call : Call {
    component = ui::kit::kitTab
    arguments = [console_n7_a_id, console_n7_a_label]
    slots = [console_n7_children]
}

console_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

console_n7_a_label : Argument {
    parameter = "label"
    form = Binding
    value = console_n7_a_label_v
}

console_n7_a_label_v : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

console_n7_children : SlotFill {
    slot = "children"
    content = [console_n8]
}

console_n8 : Body {
    form = Call
    call = console_n8_call
}

console_n8_call : Call {
    component = typeScreen
    arguments = [console_n8_a_type]
}

console_n8_a_type : Argument {
    parameter = "type"
    form = Binding
    value = console_n8_a_type_v
}

console_n8_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}
