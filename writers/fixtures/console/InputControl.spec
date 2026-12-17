spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# One input of an event as the control its type takes.
inputControl : Component {
    symbol = "InputControl"
    parameters = [inputControl_p_input]
    body = inputControl_n0
}

inputControl_p_input : Parameter {
    name = "input"
    valueType = "ui::ServiceInput"
}

inputControl_n0 : Body {
    form = Call
    call = inputControl_n0_call
}

inputControl_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [inputControl_n0_a_id]
    slots = [inputControl_n0_children]
}

inputControl_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "input"
}

inputControl_n0_children : SlotFill {
    slot = "children"
    content = [inputControl_n1]
}

inputControl_n1 : Body {
    form = Choose
    choose = inputControl_n1_choose
}

inputControl_n1_choose : Choose {
    predicate = inputControl_n1_test
    thenBody = inputControl_n2
    elseBody = inputControl_n3
}

inputControl_n1_test : Binding {
    expression = "input.kind == Text"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n2 : Body {
    form = Call
    call = inputControl_n2_call
}

inputControl_n2_call : Call {
    component = ui::kit::kitTextField
    arguments = [inputControl_n2_a_id, inputControl_n2_a_name, inputControl_n2_a_label, inputControl_n2_a_required]
    slots = [inputControl_n2_children]
}

inputControl_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

inputControl_n2_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n2_a_name_v
}

inputControl_n2_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n2_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n2_a_label_v
}

inputControl_n2_a_label_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n2_a_required : Argument {
    parameter = "required"
    form = Binding
    value = inputControl_n2_a_required_v
}

inputControl_n2_a_required_v : Binding {
    expression = "false"
}

inputControl_n2_children : SlotFill {
    slot = "children"
    content = [inputControl_n2_text]
}

inputControl_n2_text : Body {
    form = TextRuns
    runs = inputControl_n2_runs
}

inputControl_n2_runs : TextRuns {
    runs = [inputControl_n2_r0]
}

inputControl_n2_r0 : Run {
    form = Literal
    literal = "Text"
}

inputControl_n3 : Body {
    form = Choose
    choose = inputControl_n3_choose
}

inputControl_n3_choose : Choose {
    predicate = inputControl_n3_test
    thenBody = inputControl_n4
    elseBody = inputControl_n5
}

inputControl_n3_test : Binding {
    expression = "input.kind == Natural"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n4 : Body {
    form = Call
    call = inputControl_n4_call
}

inputControl_n4_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [inputControl_n4_a_id, inputControl_n4_a_name, inputControl_n4_a_label]
    slots = [inputControl_n4_children]
}

inputControl_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "natural"
}

inputControl_n4_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n4_a_name_v
}

inputControl_n4_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n4_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n4_a_label_v
}

inputControl_n4_a_label_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n4_children : SlotFill {
    slot = "children"
    content = [inputControl_n4_text]
}

inputControl_n4_text : Body {
    form = TextRuns
    runs = inputControl_n4_runs
}

inputControl_n4_runs : TextRuns {
    runs = [inputControl_n4_r0]
}

inputControl_n4_r0 : Run {
    form = Literal
    literal = "A natural number"
}

inputControl_n5 : Body {
    form = Choose
    choose = inputControl_n5_choose
}

inputControl_n5_choose : Choose {
    predicate = inputControl_n5_test
    thenBody = inputControl_n6
    elseBody = inputControl_n7
}

inputControl_n5_test : Binding {
    expression = "input.kind == Decimal"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n6 : Body {
    form = Call
    call = inputControl_n6_call
}

inputControl_n6_call : Call {
    component = ui::kit::kitDecimalField
    arguments = [inputControl_n6_a_id, inputControl_n6_a_name, inputControl_n6_a_label]
    slots = [inputControl_n6_children]
}

inputControl_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "decimal"
}

inputControl_n6_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n6_a_name_v
}

inputControl_n6_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n6_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n6_a_label_v
}

inputControl_n6_a_label_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n6_children : SlotFill {
    slot = "children"
    content = [inputControl_n6_text]
}

inputControl_n6_text : Body {
    form = TextRuns
    runs = inputControl_n6_runs
}

inputControl_n6_runs : TextRuns {
    runs = [inputControl_n6_r0]
}

inputControl_n6_r0 : Run {
    form = Literal
    literal = "A decimal number, such as 12.5"
}

inputControl_n7 : Body {
    form = Choose
    choose = inputControl_n7_choose
}

inputControl_n7_choose : Choose {
    predicate = inputControl_n7_test
    thenBody = inputControl_n8
    elseBody = inputControl_n9
}

inputControl_n7_test : Binding {
    expression = "input.kind == Duration"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n8 : Body {
    form = Call
    call = inputControl_n8_call
}

inputControl_n8_call : Call {
    component = ui::kit::kitDurationField
    arguments = [inputControl_n8_a_id, inputControl_n8_a_name, inputControl_n8_a_label]
    slots = [inputControl_n8_children]
}

inputControl_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "duration"
}

inputControl_n8_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n8_a_name_v
}

inputControl_n8_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n8_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n8_a_label_v
}

inputControl_n8_a_label_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n8_children : SlotFill {
    slot = "children"
    content = [inputControl_n8_text]
}

inputControl_n8_text : Body {
    form = TextRuns
    runs = inputControl_n8_runs
}

inputControl_n8_runs : TextRuns {
    runs = [inputControl_n8_r0]
}

inputControl_n8_r0 : Run {
    form = Literal
    literal = "A duration with its unit ms, s, m or h, such as 90m"
}

inputControl_n9 : Body {
    form = Choose
    choose = inputControl_n9_choose
}

inputControl_n9_choose : Choose {
    predicate = inputControl_n9_test
    thenBody = inputControl_n10
    elseBody = inputControl_n11
}

inputControl_n9_test : Binding {
    expression = "input.kind == Bool"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n10 : Body {
    form = Call
    call = inputControl_n10_call
}

inputControl_n10_call : Call {
    component = ui::kit::kitCheckbox
    arguments = [inputControl_n10_a_id, inputControl_n10_a_name]
    slots = [inputControl_n10_children]
}

inputControl_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "bool"
}

inputControl_n10_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n10_a_name_v
}

inputControl_n10_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n10_children : SlotFill {
    slot = "children"
    content = [inputControl_n10_text]
}

inputControl_n10_text : Body {
    form = TextRuns
    runs = inputControl_n10_runs
}

inputControl_n10_runs : TextRuns {
    runs = [inputControl_n10_r0]
}

inputControl_n10_r0 : Run {
    form = Binding
    binding = inputControl_n10_r0_v
}

inputControl_n10_r0_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n11 : Body {
    form = Call
    call = inputControl_n11_call
}

inputControl_n11_call : Call {
    component = ui::kit::kitChoice
    arguments = [inputControl_n11_a_id, inputControl_n11_a_name, inputControl_n11_a_label]
    slots = [inputControl_n11_children]
}

inputControl_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "member"
}

inputControl_n11_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n11_a_name_v
}

inputControl_n11_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n11_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n11_a_label_v
}

inputControl_n11_a_label_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n11_children : SlotFill {
    slot = "children"
    content = [inputControl_n12]
}

inputControl_n12 : Body {
    form = Repeat
    repeat = inputControl_n12_repeat
}

inputControl_n12_repeat : Repeat {
    collection = inputControl_n12_of
    item = "member"
    key = inputControl_n13_key
    body = inputControl_n13
}

inputControl_n12_of : Binding {
    expression = "input.members"
    resultType = "List"
    dependencies = ["input.members"]
}

inputControl_n13_key : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n13 : Body {
    form = Call
    call = inputControl_n13_call
}

inputControl_n13_call : Call {
    component = ui::kit::kitOption
    arguments = [inputControl_n13_a_id, inputControl_n13_a_value]
    slots = [inputControl_n13_children]
}

inputControl_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "option"
}

inputControl_n13_a_value : Argument {
    parameter = "value"
    form = Binding
    value = inputControl_n13_a_value_v
}

inputControl_n13_a_value_v : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n13_children : SlotFill {
    slot = "children"
    content = [inputControl_n13_text]
}

inputControl_n13_text : Body {
    form = TextRuns
    runs = inputControl_n13_runs
}

inputControl_n13_runs : TextRuns {
    runs = [inputControl_n13_r0]
}

inputControl_n13_r0 : Run {
    form = Binding
    binding = inputControl_n13_r0_v
}

inputControl_n13_r0_v : Binding {
    expression = "member"
    dependencies = ["member"]
}
