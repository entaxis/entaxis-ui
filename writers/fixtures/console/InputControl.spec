spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Message, Parameter, Repeat, Run, SlotFill, TextRuns}

# One input of an event as the control its type takes, labelled label; a part of an option, a list or a map is labelled by the message valueLabel, itemLabel or keyLabel with the label of the input that holds it.
inputControl : Component {
    symbol = "InputControl"
    parameters = [inputControl_p_input, inputControl_p_label, inputControl_p_itemLabel, inputControl_p_keyLabel, inputControl_p_valueLabel]
    body = inputControl_n0
}

inputControl_p_input : Parameter {
    name = "input"
    valueType = "ui::ServiceInput"
}

inputControl_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

inputControl_p_itemLabel : Parameter {
    name = "itemLabel"
    valueType = "Text"
    default = "{label} item"
}

inputControl_p_keyLabel : Parameter {
    name = "keyLabel"
    valueType = "Text"
    default = "{label} key"
}

inputControl_p_valueLabel : Parameter {
    name = "valueLabel"
    valueType = "Text"
    default = "{label} value"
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
    content = [inputControl_n1, inputControl_n3, inputControl_n5, inputControl_n7, inputControl_n9, inputControl_n11, inputControl_n13, inputControl_n17, inputControl_n21, inputControl_n28]
}

inputControl_n1 : Body {
    form = Choose
    choose = inputControl_n1_choose
}

inputControl_n1_choose : Choose {
    predicate = inputControl_n1_test
    thenBody = inputControl_n2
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
    expression = "label"
    dependencies = ["label"]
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
    expression = "label"
    dependencies = ["label"]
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
}

inputControl_n5_test : Binding {
    expression = "input.kind == Int"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n6 : Body {
    form = Call
    call = inputControl_n6_call
}

inputControl_n6_call : Call {
    component = ui::kit::kitIntegerField
    arguments = [inputControl_n6_a_id, inputControl_n6_a_name, inputControl_n6_a_label]
    slots = [inputControl_n6_children]
}

inputControl_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "integer"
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
    expression = "label"
    dependencies = ["label"]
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
    literal = "A whole number, such as -12"
}

inputControl_n7 : Body {
    form = Choose
    choose = inputControl_n7_choose
}

inputControl_n7_choose : Choose {
    predicate = inputControl_n7_test
    thenBody = inputControl_n8
}

inputControl_n7_test : Binding {
    expression = "input.kind == Decimal"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n8 : Body {
    form = Call
    call = inputControl_n8_call
}

inputControl_n8_call : Call {
    component = ui::kit::kitDecimalField
    arguments = [inputControl_n8_a_id, inputControl_n8_a_name, inputControl_n8_a_label]
    slots = [inputControl_n8_children]
}

inputControl_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "decimal"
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
    expression = "label"
    dependencies = ["label"]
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
    literal = "A decimal number, such as 12.5"
}

inputControl_n9 : Body {
    form = Choose
    choose = inputControl_n9_choose
}

inputControl_n9_choose : Choose {
    predicate = inputControl_n9_test
    thenBody = inputControl_n10
}

inputControl_n9_test : Binding {
    expression = "input.kind == Duration"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n10 : Body {
    form = Call
    call = inputControl_n10_call
}

inputControl_n10_call : Call {
    component = ui::kit::kitDurationField
    arguments = [inputControl_n10_a_id, inputControl_n10_a_name, inputControl_n10_a_label]
    slots = [inputControl_n10_children]
}

inputControl_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "duration"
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

inputControl_n10_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n10_a_label_v
}

inputControl_n10_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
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
    form = Literal
    literal = "A duration with its unit ms, s, m or h, such as 90m"
}

inputControl_n11 : Body {
    form = Choose
    choose = inputControl_n11_choose
}

inputControl_n11_choose : Choose {
    predicate = inputControl_n11_test
    thenBody = inputControl_n12
}

inputControl_n11_test : Binding {
    expression = "input.kind == Bool"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n12 : Body {
    form = Call
    call = inputControl_n12_call
}

inputControl_n12_call : Call {
    component = ui::kit::kitCheckbox
    arguments = [inputControl_n12_a_id, inputControl_n12_a_name]
    slots = [inputControl_n12_children]
}

inputControl_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "bool"
}

inputControl_n12_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n12_a_name_v
}

inputControl_n12_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n12_children : SlotFill {
    slot = "children"
    content = [inputControl_n12_text]
}

inputControl_n12_text : Body {
    form = TextRuns
    runs = inputControl_n12_runs
}

inputControl_n12_runs : TextRuns {
    runs = [inputControl_n12_r0]
}

inputControl_n12_r0 : Run {
    form = Binding
    binding = inputControl_n12_r0_v
}

inputControl_n12_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n13 : Body {
    form = Choose
    choose = inputControl_n13_choose
}

inputControl_n13_choose : Choose {
    predicate = inputControl_n13_test
    thenBody = inputControl_n14
}

inputControl_n13_test : Binding {
    expression = "input.kind == Optional"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n14 : Body {
    form = Call
    call = inputControl_n14_call
}

inputControl_n14_call : Call {
    component = ui::kit::kitOptionalField
    arguments = [inputControl_n14_a_id, inputControl_n14_a_name, inputControl_n14_a_label]
    slots = [inputControl_n14_children]
}

inputControl_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "optional"
}

inputControl_n14_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n14_a_name_v
}

inputControl_n14_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n14_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n14_a_label_v
}

inputControl_n14_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n14_children : SlotFill {
    slot = "children"
    content = [inputControl_n15]
}

inputControl_n15 : Body {
    form = Repeat
    repeat = inputControl_n15_repeat
}

inputControl_n15_repeat : Repeat {
    collection = inputControl_n15_of
    item = "part"
    key = inputControl_n16_key
    body = inputControl_n16
}

inputControl_n15_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n16_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n16 : Body {
    form = Call
    call = inputControl_n16_call
}

inputControl_n16_call : Call {
    component = inputControl
    arguments = [inputControl_n16_a_input, inputControl_n16_a_label]
}

inputControl_n16_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n16_a_input_v
}

inputControl_n16_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n16_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n16_a_label_message
}

inputControl_n16_a_label_message : Message {
    key = "valueLabel"
    arguments = [inputControl_n16_a_label_message_label]
}

inputControl_n16_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n16_a_label_message_label_v
}

inputControl_n16_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n17 : Body {
    form = Choose
    choose = inputControl_n17_choose
}

inputControl_n17_choose : Choose {
    predicate = inputControl_n17_test
    thenBody = inputControl_n18
}

inputControl_n17_test : Binding {
    expression = "input.kind == List"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n18 : Body {
    form = Call
    call = inputControl_n18_call
}

inputControl_n18_call : Call {
    component = ui::kit::kitListField
    arguments = [inputControl_n18_a_id, inputControl_n18_a_name, inputControl_n18_a_label]
    slots = [inputControl_n18_children]
}

inputControl_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "list"
}

inputControl_n18_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n18_a_name_v
}

inputControl_n18_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n18_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n18_a_label_v
}

inputControl_n18_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n18_children : SlotFill {
    slot = "children"
    content = [inputControl_n19]
}

inputControl_n19 : Body {
    form = Repeat
    repeat = inputControl_n19_repeat
}

inputControl_n19_repeat : Repeat {
    collection = inputControl_n19_of
    item = "part"
    key = inputControl_n20_key
    body = inputControl_n20
}

inputControl_n19_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n20_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n20 : Body {
    form = Call
    call = inputControl_n20_call
}

inputControl_n20_call : Call {
    component = inputControl
    arguments = [inputControl_n20_a_input, inputControl_n20_a_label]
}

inputControl_n20_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n20_a_input_v
}

inputControl_n20_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n20_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n20_a_label_message
}

inputControl_n20_a_label_message : Message {
    key = "itemLabel"
    arguments = [inputControl_n20_a_label_message_label]
}

inputControl_n20_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n20_a_label_message_label_v
}

inputControl_n20_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n21 : Body {
    form = Choose
    choose = inputControl_n21_choose
}

inputControl_n21_choose : Choose {
    predicate = inputControl_n21_test
    thenBody = inputControl_n22
}

inputControl_n21_test : Binding {
    expression = "input.kind == Map"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n22 : Body {
    form = Call
    call = inputControl_n22_call
}

inputControl_n22_call : Call {
    component = ui::kit::kitMapField
    arguments = [inputControl_n22_a_id, inputControl_n22_a_name, inputControl_n22_a_label]
    slots = [inputControl_n22_children]
}

inputControl_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "map"
}

inputControl_n22_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n22_a_name_v
}

inputControl_n22_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n22_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n22_a_label_v
}

inputControl_n22_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n22_children : SlotFill {
    slot = "children"
    content = [inputControl_n23]
}

inputControl_n23 : Body {
    form = Repeat
    repeat = inputControl_n23_repeat
}

inputControl_n23_repeat : Repeat {
    collection = inputControl_n23_of
    item = "part"
    key = inputControl_n24_key
    body = inputControl_n24
}

inputControl_n23_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n24_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n24 : Body {
    form = Call
    call = inputControl_n24_call
}

inputControl_n24_call : Call {
    component = ui::kit::kitStack
    arguments = [inputControl_n24_a_id]
    slots = [inputControl_n24_children]
}

inputControl_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

inputControl_n24_children : SlotFill {
    slot = "children"
    content = [inputControl_n25]
}

inputControl_n25 : Body {
    form = Choose
    choose = inputControl_n25_choose
}

inputControl_n25_choose : Choose {
    predicate = inputControl_n25_test
    thenBody = inputControl_n26
    elseBody = inputControl_n27
}

inputControl_n25_test : Binding {
    expression = "part.name == \"key\""
    resultType = "Bool"
    dependencies = ["part.name"]
}

inputControl_n26 : Body {
    form = Call
    call = inputControl_n26_call
}

inputControl_n26_call : Call {
    component = inputControl
    arguments = [inputControl_n26_a_input, inputControl_n26_a_label]
}

inputControl_n26_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n26_a_input_v
}

inputControl_n26_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n26_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n26_a_label_message
}

inputControl_n26_a_label_message : Message {
    key = "keyLabel"
    arguments = [inputControl_n26_a_label_message_label]
}

inputControl_n26_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n26_a_label_message_label_v
}

inputControl_n26_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n27 : Body {
    form = Call
    call = inputControl_n27_call
}

inputControl_n27_call : Call {
    component = inputControl
    arguments = [inputControl_n27_a_input, inputControl_n27_a_label]
}

inputControl_n27_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n27_a_input_v
}

inputControl_n27_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n27_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n27_a_label_message
}

inputControl_n27_a_label_message : Message {
    key = "valueLabel"
    arguments = [inputControl_n27_a_label_message_label]
}

inputControl_n27_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n27_a_label_message_label_v
}

inputControl_n27_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n28 : Body {
    form = Choose
    choose = inputControl_n28_choose
}

inputControl_n28_choose : Choose {
    predicate = inputControl_n28_test
    thenBody = inputControl_n29
}

inputControl_n28_test : Binding {
    expression = "input.kind == Member"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n29 : Body {
    form = Call
    call = inputControl_n29_call
}

inputControl_n29_call : Call {
    component = ui::kit::kitChoice
    arguments = [inputControl_n29_a_id, inputControl_n29_a_name, inputControl_n29_a_label, inputControl_n29_a_closedSet]
    slots = [inputControl_n29_children]
}

inputControl_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "member"
}

inputControl_n29_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n29_a_name_v
}

inputControl_n29_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n29_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n29_a_label_v
}

inputControl_n29_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n29_a_closedSet : Argument {
    parameter = "closedSet"
    form = Binding
    value = inputControl_n29_a_closedSet_v
}

inputControl_n29_a_closedSet_v : Binding {
    expression = "input.closedSet"
    dependencies = ["input.closedSet"]
}

inputControl_n29_children : SlotFill {
    slot = "children"
    content = [inputControl_n30]
}

inputControl_n30 : Body {
    form = Repeat
    repeat = inputControl_n30_repeat
}

inputControl_n30_repeat : Repeat {
    collection = inputControl_n30_of
    item = "member"
    key = inputControl_n31_key
    body = inputControl_n31
}

inputControl_n30_of : Binding {
    expression = "input.members"
    resultType = "List"
    dependencies = ["input.members"]
}

inputControl_n31_key : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n31 : Body {
    form = Call
    call = inputControl_n31_call
}

inputControl_n31_call : Call {
    component = ui::kit::kitOption
    arguments = [inputControl_n31_a_id, inputControl_n31_a_value]
    slots = [inputControl_n31_children]
}

inputControl_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "option"
}

inputControl_n31_a_value : Argument {
    parameter = "value"
    form = Binding
    value = inputControl_n31_a_value_v
}

inputControl_n31_a_value_v : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n31_children : SlotFill {
    slot = "children"
    content = [inputControl_n31_text]
}

inputControl_n31_text : Body {
    form = TextRuns
    runs = inputControl_n31_runs
}

inputControl_n31_runs : TextRuns {
    runs = [inputControl_n31_r0]
}

inputControl_n31_r0 : Run {
    form = Binding
    binding = inputControl_n31_r0_v
}

inputControl_n31_r0_v : Binding {
    expression = "member"
    dependencies = ["member"]
}
