spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# One service type, a toolbar of its facts, its declaration from the model in panels and its instances from the service as a grid of cards under the status of their read; the messages of a failed read name its status, code, reason or detail, or the method and path its recorded answers do not answer.
typeScreen : Component {
    symbol = "TypeScreen"
    parameters = [typeScreen_p_type]
    body = typeScreen_n0
}

typeScreen_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

typeScreen_n0 : Body {
    form = Call
    call = typeScreen_n0_call
}

typeScreen_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [typeScreen_n0_a_id]
    slots = [typeScreen_n0_children]
}

typeScreen_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "screen"
}

typeScreen_n0_children : SlotFill {
    slot = "children"
    content = [typeScreen_n1, typeScreen_n10, typeScreen_n11]
}

typeScreen_n1 : Body {
    form = Call
    call = typeScreen_n1_call
}

typeScreen_n1_call : Call {
    component = ui::kit::kitToolbar
    arguments = [typeScreen_n1_a_id]
    slots = [typeScreen_n1_children]
}

typeScreen_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "toolbar"
}

typeScreen_n1_children : SlotFill {
    slot = "children"
    content = [typeScreen_n2, typeScreen_n3, typeScreen_n6]
}

typeScreen_n2 : Body {
    form = Call
    call = typeScreen_n2_call
}

typeScreen_n2_call : Call {
    component = ui::kit::kitSubheading
    arguments = [typeScreen_n2_a_id]
    slots = [typeScreen_n2_children]
}

typeScreen_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

typeScreen_n2_children : SlotFill {
    slot = "children"
    content = [typeScreen_n2_text]
}

typeScreen_n2_text : Body {
    form = TextRuns
    runs = typeScreen_n2_runs
}

typeScreen_n2_runs : TextRuns {
    runs = [typeScreen_n2_r0]
}

typeScreen_n2_r0 : Run {
    form = Binding
    binding = typeScreen_n2_r0_v
}

typeScreen_n2_r0_v : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

typeScreen_n3 : Body {
    form = Call
    call = typeScreen_n3_call
}

typeScreen_n3_call : Call {
    component = ui::kit::kitStatTile
    arguments = [typeScreen_n3_a_id]
    slots = [typeScreen_n3_children]
}

typeScreen_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "path"
}

typeScreen_n3_children : SlotFill {
    slot = "children"
    content = [typeScreen_n4, typeScreen_n5]
}

typeScreen_n4 : Body {
    form = Call
    call = typeScreen_n4_call
}

typeScreen_n4_call : Call {
    component = ui::kit::kitLabel
    arguments = [typeScreen_n4_a_id]
    slots = [typeScreen_n4_children]
}

typeScreen_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

typeScreen_n4_children : SlotFill {
    slot = "children"
    content = [typeScreen_n4_text]
}

typeScreen_n4_text : Body {
    form = TextRuns
    runs = typeScreen_n4_runs
}

typeScreen_n4_runs : TextRuns {
    runs = [typeScreen_n4_r0]
}

typeScreen_n4_r0 : Run {
    form = Literal
    literal = "Path"
}

typeScreen_n5 : Body {
    form = Call
    call = typeScreen_n5_call
}

typeScreen_n5_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeScreen_n5_a_id]
    slots = [typeScreen_n5_children]
}

typeScreen_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

typeScreen_n5_children : SlotFill {
    slot = "children"
    content = [typeScreen_n5_text]
}

typeScreen_n5_text : Body {
    form = TextRuns
    runs = typeScreen_n5_runs
}

typeScreen_n5_runs : TextRuns {
    runs = [typeScreen_n5_r0]
}

typeScreen_n5_r0 : Run {
    form = Binding
    binding = typeScreen_n5_r0_v
}

typeScreen_n5_r0_v : Binding {
    expression = "type.listPath"
    dependencies = ["type.listPath"]
}

typeScreen_n6 : Body {
    form = Choose
    choose = typeScreen_n6_choose
}

typeScreen_n6_choose : Choose {
    predicate = typeScreen_n6_test
    thenBody = typeScreen_n7
}

typeScreen_n6_test : Binding {
    expression = "type.stateField != \"\""
    resultType = "Bool"
    dependencies = ["type.stateField"]
}

typeScreen_n7 : Body {
    form = Call
    call = typeScreen_n7_call
}

typeScreen_n7_call : Call {
    component = ui::kit::kitStatTile
    arguments = [typeScreen_n7_a_id]
    slots = [typeScreen_n7_children]
}

typeScreen_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state-field"
}

typeScreen_n7_children : SlotFill {
    slot = "children"
    content = [typeScreen_n8, typeScreen_n9]
}

typeScreen_n8 : Body {
    form = Call
    call = typeScreen_n8_call
}

typeScreen_n8_call : Call {
    component = ui::kit::kitLabel
    arguments = [typeScreen_n8_a_id]
    slots = [typeScreen_n8_children]
}

typeScreen_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

typeScreen_n8_children : SlotFill {
    slot = "children"
    content = [typeScreen_n8_text]
}

typeScreen_n8_text : Body {
    form = TextRuns
    runs = typeScreen_n8_runs
}

typeScreen_n8_runs : TextRuns {
    runs = [typeScreen_n8_r0]
}

typeScreen_n8_r0 : Run {
    form = Literal
    literal = "State field"
}

typeScreen_n9 : Body {
    form = Call
    call = typeScreen_n9_call
}

typeScreen_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeScreen_n9_a_id]
    slots = [typeScreen_n9_children]
}

typeScreen_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

typeScreen_n9_children : SlotFill {
    slot = "children"
    content = [typeScreen_n9_text]
}

typeScreen_n9_text : Body {
    form = TextRuns
    runs = typeScreen_n9_runs
}

typeScreen_n9_runs : TextRuns {
    runs = [typeScreen_n9_r0]
}

typeScreen_n9_r0 : Run {
    form = Binding
    binding = typeScreen_n9_r0_v
}

typeScreen_n9_r0_v : Binding {
    expression = "type.stateField"
    dependencies = ["type.stateField"]
}

typeScreen_n10 : Body {
    form = Call
    call = typeScreen_n10_call
}

typeScreen_n10_call : Call {
    component = typeView
    arguments = [typeScreen_n10_a_type]
}

typeScreen_n10_a_type : Argument {
    parameter = "type"
    form = Binding
    value = typeScreen_n10_a_type_v
}

typeScreen_n10_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

typeScreen_n11 : Body {
    form = Query
    query = typeScreen_n11_query
}

typeScreen_n11_query : Query {
    source = instances
    arguments = [typeScreen_n11_a_path]
    as = "list"
    body = typeScreen_n12
    messages = [typeScreen_n11_httpMessage, typeScreen_n11_httpTextMessage, typeScreen_n11_httpEmptyMessage, typeScreen_n11_networkMessage, typeScreen_n11_answerMessage, typeScreen_n11_inputMessage, typeScreen_n11_unrecordedMessage]
}

typeScreen_n11_a_path : Argument {
    parameter = "path"
    form = Binding
    value = typeScreen_n11_a_path_v
}

typeScreen_n11_a_path_v : Binding {
    expression = "type.listPath"
    dependencies = ["type.listPath"]
}

typeScreen_n11_httpMessage : MessageText {
    code = "http"
    text = typeScreen_n11_httpMessage_text
}

typeScreen_n11_httpMessage_text : TextRuns {
    runs = [typeScreen_n11_httpMessage_text_r0]
}

typeScreen_n11_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

typeScreen_n11_httpTextMessage : MessageText {
    code = "httpText"
    text = typeScreen_n11_httpTextMessage_text
}

typeScreen_n11_httpTextMessage_text : TextRuns {
    runs = [typeScreen_n11_httpTextMessage_text_r0]
}

typeScreen_n11_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

typeScreen_n11_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = typeScreen_n11_httpEmptyMessage_text
}

typeScreen_n11_httpEmptyMessage_text : TextRuns {
    runs = [typeScreen_n11_httpEmptyMessage_text_r0]
}

typeScreen_n11_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

typeScreen_n11_networkMessage : MessageText {
    code = "network"
    text = typeScreen_n11_networkMessage_text
}

typeScreen_n11_networkMessage_text : TextRuns {
    runs = [typeScreen_n11_networkMessage_text_r0]
}

typeScreen_n11_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

typeScreen_n11_answerMessage : MessageText {
    code = "answer"
    text = typeScreen_n11_answerMessage_text
}

typeScreen_n11_answerMessage_text : TextRuns {
    runs = [typeScreen_n11_answerMessage_text_r0]
}

typeScreen_n11_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

typeScreen_n11_inputMessage : MessageText {
    code = "input"
    text = typeScreen_n11_inputMessage_text
}

typeScreen_n11_inputMessage_text : TextRuns {
    runs = [typeScreen_n11_inputMessage_text_r0]
}

typeScreen_n11_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

typeScreen_n11_unrecordedMessage : MessageText {
    code = "unrecorded"
    text = typeScreen_n11_unrecordedMessage_text
}

typeScreen_n11_unrecordedMessage_text : TextRuns {
    runs = [typeScreen_n11_unrecordedMessage_text_r0]
}

typeScreen_n11_unrecordedMessage_text_r0 : Run {
    form = Literal
    literal = "not recorded: {method} {path}"
}

typeScreen_n12 : Body {
    form = Call
    call = typeScreen_n12_call
}

typeScreen_n12_call : Call {
    component = ui::kit::kitStack
    arguments = [typeScreen_n12_a_id]
    slots = [typeScreen_n12_children]
}

typeScreen_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

typeScreen_n12_children : SlotFill {
    slot = "children"
    content = [typeScreen_n13, typeScreen_n16, typeScreen_n18]
}

typeScreen_n13 : Body {
    form = Call
    call = typeScreen_n13_call
}

typeScreen_n13_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [typeScreen_n13_a_id]
    slots = [typeScreen_n13_children]
}

typeScreen_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances-head"
}

typeScreen_n13_children : SlotFill {
    slot = "children"
    content = [typeScreen_n14, typeScreen_n15]
}

typeScreen_n14 : Body {
    form = Call
    call = typeScreen_n14_call
}

typeScreen_n14_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [typeScreen_n14_a_id, typeScreen_n14_a_level]
    slots = [typeScreen_n14_children]
}

typeScreen_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances-title"
}

typeScreen_n14_a_level : Argument {
    parameter = "level"
    form = Binding
    value = typeScreen_n14_a_level_v
}

typeScreen_n14_a_level_v : Binding {
    expression = "3"
}

typeScreen_n14_children : SlotFill {
    slot = "children"
    content = [typeScreen_n14_text]
}

typeScreen_n14_text : Body {
    form = TextRuns
    runs = typeScreen_n14_runs
}

typeScreen_n14_runs : TextRuns {
    runs = [typeScreen_n14_r0]
}

typeScreen_n14_r0 : Run {
    form = Literal
    literal = "Instances"
}

typeScreen_n15 : Body {
    form = Call
    call = typeScreen_n15_call
}

typeScreen_n15_call : Call {
    component = ui::kit::kitStatus
    arguments = [typeScreen_n15_a_id]
    slots = [typeScreen_n15_children]
}

typeScreen_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read"
}

typeScreen_n15_children : SlotFill {
    slot = "children"
    content = [typeScreen_n15_text]
}

typeScreen_n15_text : Body {
    form = TextRuns
    runs = typeScreen_n15_runs
}

typeScreen_n15_runs : TextRuns {
    runs = [typeScreen_n15_r0]
}

typeScreen_n15_r0 : Run {
    form = Binding
    binding = typeScreen_n15_r0_v
}

typeScreen_n15_r0_v : Binding {
    expression = "list.phase"
    dependencies = ["list.phase"]
}

typeScreen_n16 : Body {
    form = Choose
    choose = typeScreen_n16_choose
}

typeScreen_n16_choose : Choose {
    predicate = typeScreen_n16_test
    thenBody = typeScreen_n17
}

typeScreen_n16_test : Binding {
    expression = "list.phase == Failed"
    resultType = "Bool"
    dependencies = ["list.phase"]
}

typeScreen_n17 : Body {
    form = Call
    call = typeScreen_n17_call
}

typeScreen_n17_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [typeScreen_n17_a_id]
    slots = [typeScreen_n17_children]
}

typeScreen_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

typeScreen_n17_children : SlotFill {
    slot = "children"
    content = [typeScreen_n17_text]
}

typeScreen_n17_text : Body {
    form = TextRuns
    runs = typeScreen_n17_runs
}

typeScreen_n17_runs : TextRuns {
    runs = [typeScreen_n17_r0, typeScreen_n17_r1, typeScreen_n17_r2, typeScreen_n17_r3]
}

typeScreen_n17_r0 : Run {
    form = Literal
    literal = "Could not read "
}

typeScreen_n17_r1 : Run {
    form = Binding
    binding = typeScreen_n17_r1_v
}

typeScreen_n17_r1_v : Binding {
    expression = "type.listPath"
    dependencies = ["type.listPath"]
}

typeScreen_n17_r2 : Run {
    form = Literal
    literal = ": "
}

typeScreen_n17_r3 : Run {
    form = Binding
    binding = typeScreen_n17_r3_v
}

typeScreen_n17_r3_v : Binding {
    expression = "list.error"
    dependencies = ["list.error"]
}

typeScreen_n18 : Body {
    form = Call
    call = typeScreen_n18_call
}

typeScreen_n18_call : Call {
    component = ui::kit::kitCardGrid
    arguments = [typeScreen_n18_a_id, typeScreen_n18_a_label]
    slots = [typeScreen_n18_children]
}

typeScreen_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances"
}

typeScreen_n18_a_label : Argument {
    parameter = "label"
    form = Binding
    value = typeScreen_n18_a_label_v
}

typeScreen_n18_a_label_v : Binding {
    expression = "type.listPath"
    dependencies = ["type.listPath"]
}

typeScreen_n18_children : SlotFill {
    slot = "children"
    content = [typeScreen_n19]
}

typeScreen_n19 : Body {
    form = Repeat
    repeat = typeScreen_n19_repeat
}

typeScreen_n19_repeat : Repeat {
    collection = typeScreen_n19_of
    item = "instance"
    key = typeScreen_n20_key
    body = typeScreen_n20
}

typeScreen_n19_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

typeScreen_n20_key : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

typeScreen_n20 : Body {
    form = Call
    call = typeScreen_n20_call
}

typeScreen_n20_call : Call {
    component = instanceView
    arguments = [typeScreen_n20_a_type, typeScreen_n20_a_instance]
}

typeScreen_n20_a_type : Argument {
    parameter = "type"
    form = Binding
    value = typeScreen_n20_a_type_v
}

typeScreen_n20_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

typeScreen_n20_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = typeScreen_n20_a_instance_v
}

typeScreen_n20_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}
