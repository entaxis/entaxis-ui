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
    expression = "label"
    dependencies = ["label"]
}

inputControl_n11 : Body {
    form = Choose
    choose = inputControl_n11_choose
}

inputControl_n11_choose : Choose {
    predicate = inputControl_n11_test
    thenBody = inputControl_n12
    elseBody = inputControl_n15
}

inputControl_n11_test : Binding {
    expression = "input.kind == Optional"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n12 : Body {
    form = Call
    call = inputControl_n12_call
}

inputControl_n12_call : Call {
    component = ui::kit::kitOptionalField
    arguments = [inputControl_n12_a_id, inputControl_n12_a_name, inputControl_n12_a_label]
    slots = [inputControl_n12_children]
}

inputControl_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "optional"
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

inputControl_n12_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n12_a_label_v
}

inputControl_n12_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n12_children : SlotFill {
    slot = "children"
    content = [inputControl_n13]
}

inputControl_n13 : Body {
    form = Repeat
    repeat = inputControl_n13_repeat
}

inputControl_n13_repeat : Repeat {
    collection = inputControl_n13_of
    item = "part"
    key = inputControl_n14_key
    body = inputControl_n14
}

inputControl_n13_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n14_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n14 : Body {
    form = Call
    call = inputControl_n14_call
}

inputControl_n14_call : Call {
    component = inputControl
    arguments = [inputControl_n14_a_input, inputControl_n14_a_label]
}

inputControl_n14_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n14_a_input_v
}

inputControl_n14_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n14_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n14_a_label_message
}

inputControl_n14_a_label_message : Message {
    key = "valueLabel"
    arguments = [inputControl_n14_a_label_message_label]
}

inputControl_n14_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n14_a_label_message_label_v
}

inputControl_n14_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n15 : Body {
    form = Choose
    choose = inputControl_n15_choose
}

inputControl_n15_choose : Choose {
    predicate = inputControl_n15_test
    thenBody = inputControl_n16
    elseBody = inputControl_n19
}

inputControl_n15_test : Binding {
    expression = "input.kind == List"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n16 : Body {
    form = Call
    call = inputControl_n16_call
}

inputControl_n16_call : Call {
    component = ui::kit::kitListField
    arguments = [inputControl_n16_a_id, inputControl_n16_a_name, inputControl_n16_a_label]
    slots = [inputControl_n16_children]
}

inputControl_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "list"
}

inputControl_n16_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n16_a_name_v
}

inputControl_n16_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n16_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n16_a_label_v
}

inputControl_n16_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n16_children : SlotFill {
    slot = "children"
    content = [inputControl_n17]
}

inputControl_n17 : Body {
    form = Repeat
    repeat = inputControl_n17_repeat
}

inputControl_n17_repeat : Repeat {
    collection = inputControl_n17_of
    item = "part"
    key = inputControl_n18_key
    body = inputControl_n18
}

inputControl_n17_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n18_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n18 : Body {
    form = Call
    call = inputControl_n18_call
}

inputControl_n18_call : Call {
    component = inputControl
    arguments = [inputControl_n18_a_input, inputControl_n18_a_label]
}

inputControl_n18_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n18_a_input_v
}

inputControl_n18_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n18_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n18_a_label_message
}

inputControl_n18_a_label_message : Message {
    key = "itemLabel"
    arguments = [inputControl_n18_a_label_message_label]
}

inputControl_n18_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n18_a_label_message_label_v
}

inputControl_n18_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n19 : Body {
    form = Choose
    choose = inputControl_n19_choose
}

inputControl_n19_choose : Choose {
    predicate = inputControl_n19_test
    thenBody = inputControl_n20
    elseBody = inputControl_n26
}

inputControl_n19_test : Binding {
    expression = "input.kind == Map"
    resultType = "Bool"
    dependencies = ["input.kind"]
}

inputControl_n20 : Body {
    form = Call
    call = inputControl_n20_call
}

inputControl_n20_call : Call {
    component = ui::kit::kitMapField
    arguments = [inputControl_n20_a_id, inputControl_n20_a_name, inputControl_n20_a_label]
    slots = [inputControl_n20_children]
}

inputControl_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "map"
}

inputControl_n20_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n20_a_name_v
}

inputControl_n20_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n20_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n20_a_label_v
}

inputControl_n20_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n20_children : SlotFill {
    slot = "children"
    content = [inputControl_n21]
}

inputControl_n21 : Body {
    form = Repeat
    repeat = inputControl_n21_repeat
}

inputControl_n21_repeat : Repeat {
    collection = inputControl_n21_of
    item = "part"
    key = inputControl_n22_key
    body = inputControl_n22
}

inputControl_n21_of : Binding {
    expression = "input.parts"
    resultType = "List"
    dependencies = ["input.parts"]
}

inputControl_n22_key : Binding {
    expression = "part.name"
    dependencies = ["part.name"]
}

inputControl_n22 : Body {
    form = Call
    call = inputControl_n22_call
}

inputControl_n22_call : Call {
    component = ui::kit::kitStack
    arguments = [inputControl_n22_a_id]
    slots = [inputControl_n22_children]
}

inputControl_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

inputControl_n22_children : SlotFill {
    slot = "children"
    content = [inputControl_n23]
}

inputControl_n23 : Body {
    form = Choose
    choose = inputControl_n23_choose
}

inputControl_n23_choose : Choose {
    predicate = inputControl_n23_test
    thenBody = inputControl_n24
    elseBody = inputControl_n25
}

inputControl_n23_test : Binding {
    expression = "part.name == \"key\""
    resultType = "Bool"
    dependencies = ["part.name"]
}

inputControl_n24 : Body {
    form = Call
    call = inputControl_n24_call
}

inputControl_n24_call : Call {
    component = inputControl
    arguments = [inputControl_n24_a_input, inputControl_n24_a_label]
}

inputControl_n24_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n24_a_input_v
}

inputControl_n24_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n24_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n24_a_label_message
}

inputControl_n24_a_label_message : Message {
    key = "keyLabel"
    arguments = [inputControl_n24_a_label_message_label]
}

inputControl_n24_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n24_a_label_message_label_v
}

inputControl_n24_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n25 : Body {
    form = Call
    call = inputControl_n25_call
}

inputControl_n25_call : Call {
    component = inputControl
    arguments = [inputControl_n25_a_input, inputControl_n25_a_label]
}

inputControl_n25_a_input : Argument {
    parameter = "input"
    form = Binding
    value = inputControl_n25_a_input_v
}

inputControl_n25_a_input_v : Binding {
    expression = "part"
    dependencies = ["part"]
}

inputControl_n25_a_label : Argument {
    parameter = "label"
    form = Message
    message = inputControl_n25_a_label_message
}

inputControl_n25_a_label_message : Message {
    key = "valueLabel"
    arguments = [inputControl_n25_a_label_message_label]
}

inputControl_n25_a_label_message_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n25_a_label_message_label_v
}

inputControl_n25_a_label_message_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n26 : Body {
    form = Call
    call = inputControl_n26_call
}

inputControl_n26_call : Call {
    component = ui::kit::kitChoice
    arguments = [inputControl_n26_a_id, inputControl_n26_a_name, inputControl_n26_a_label, inputControl_n26_a_closedSet]
    slots = [inputControl_n26_children]
}

inputControl_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "member"
}

inputControl_n26_a_name : Argument {
    parameter = "name"
    form = Binding
    value = inputControl_n26_a_name_v
}

inputControl_n26_a_name_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

inputControl_n26_a_label : Argument {
    parameter = "label"
    form = Binding
    value = inputControl_n26_a_label_v
}

inputControl_n26_a_label_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

inputControl_n26_a_closedSet : Argument {
    parameter = "closedSet"
    form = Binding
    value = inputControl_n26_a_closedSet_v
}

inputControl_n26_a_closedSet_v : Binding {
    expression = "input.closedSet"
    dependencies = ["input.closedSet"]
}

inputControl_n26_children : SlotFill {
    slot = "children"
    content = [inputControl_n27]
}

inputControl_n27 : Body {
    form = Repeat
    repeat = inputControl_n27_repeat
}

inputControl_n27_repeat : Repeat {
    collection = inputControl_n27_of
    item = "member"
    key = inputControl_n28_key
    body = inputControl_n28
}

inputControl_n27_of : Binding {
    expression = "input.members"
    resultType = "List"
    dependencies = ["input.members"]
}

inputControl_n28_key : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n28 : Body {
    form = Call
    call = inputControl_n28_call
}

inputControl_n28_call : Call {
    component = ui::kit::kitOption
    arguments = [inputControl_n28_a_id, inputControl_n28_a_value]
    slots = [inputControl_n28_children]
}

inputControl_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "option"
}

inputControl_n28_a_value : Argument {
    parameter = "value"
    form = Binding
    value = inputControl_n28_a_value_v
}

inputControl_n28_a_value_v : Binding {
    expression = "member"
    dependencies = ["member"]
}

inputControl_n28_children : SlotFill {
    slot = "children"
    content = [inputControl_n28_text]
}

inputControl_n28_text : Body {
    form = TextRuns
    runs = inputControl_n28_runs
}

inputControl_n28_runs : TextRuns {
    runs = [inputControl_n28_r0]
}

inputControl_n28_r0 : Run {
    form = Binding
    binding = inputControl_n28_r0_v
}

inputControl_n28_r0_v : Binding {
    expression = "member"
    dependencies = ["member"]
}
