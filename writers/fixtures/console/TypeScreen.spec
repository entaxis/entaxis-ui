spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# One service type, its declaration from the model and its instances from the service as a grid of cards; the messages of a failed read name its status, code, reason or detail.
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
    content = [typeScreen_n1, typeScreen_n2, typeScreen_n3]
}

typeScreen_n1 : Body {
    form = Call
    call = typeScreen_n1_call
}

typeScreen_n1_call : Call {
    component = ui::kit::kitSubheading
    arguments = [typeScreen_n1_a_id]
    slots = [typeScreen_n1_children]
}

typeScreen_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

typeScreen_n1_children : SlotFill {
    slot = "children"
    content = [typeScreen_n1_text]
}

typeScreen_n1_text : Body {
    form = TextRuns
    runs = typeScreen_n1_runs
}

typeScreen_n1_runs : TextRuns {
    runs = [typeScreen_n1_r0]
}

typeScreen_n1_r0 : Run {
    form = Binding
    binding = typeScreen_n1_r0_v
}

typeScreen_n1_r0_v : Binding {
    expression = "type.name"
    dependencies = ["type.name"]
}

typeScreen_n2 : Body {
    form = Call
    call = typeScreen_n2_call
}

typeScreen_n2_call : Call {
    component = typeView
    arguments = [typeScreen_n2_a_type]
}

typeScreen_n2_a_type : Argument {
    parameter = "type"
    form = Binding
    value = typeScreen_n2_a_type_v
}

typeScreen_n2_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

typeScreen_n3 : Body {
    form = Query
    query = typeScreen_n3_query
}

typeScreen_n3_query : Query {
    source = instances
    arguments = [typeScreen_n3_a_collection]
    as = "list"
    body = typeScreen_n4
    messages = [typeScreen_n3_httpMessage, typeScreen_n3_httpTextMessage, typeScreen_n3_httpEmptyMessage, typeScreen_n3_networkMessage, typeScreen_n3_answerMessage, typeScreen_n3_inputMessage]
}

typeScreen_n3_a_collection : Argument {
    parameter = "collection"
    form = Binding
    value = typeScreen_n3_a_collection_v
}

typeScreen_n3_a_collection_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n3_httpMessage : MessageText {
    code = "http"
    text = typeScreen_n3_httpMessage_text
}

typeScreen_n3_httpMessage_text : TextRuns {
    runs = [typeScreen_n3_httpMessage_text_r0]
}

typeScreen_n3_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

typeScreen_n3_httpTextMessage : MessageText {
    code = "httpText"
    text = typeScreen_n3_httpTextMessage_text
}

typeScreen_n3_httpTextMessage_text : TextRuns {
    runs = [typeScreen_n3_httpTextMessage_text_r0]
}

typeScreen_n3_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

typeScreen_n3_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = typeScreen_n3_httpEmptyMessage_text
}

typeScreen_n3_httpEmptyMessage_text : TextRuns {
    runs = [typeScreen_n3_httpEmptyMessage_text_r0]
}

typeScreen_n3_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

typeScreen_n3_networkMessage : MessageText {
    code = "network"
    text = typeScreen_n3_networkMessage_text
}

typeScreen_n3_networkMessage_text : TextRuns {
    runs = [typeScreen_n3_networkMessage_text_r0]
}

typeScreen_n3_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

typeScreen_n3_answerMessage : MessageText {
    code = "answer"
    text = typeScreen_n3_answerMessage_text
}

typeScreen_n3_answerMessage_text : TextRuns {
    runs = [typeScreen_n3_answerMessage_text_r0]
}

typeScreen_n3_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

typeScreen_n3_inputMessage : MessageText {
    code = "input"
    text = typeScreen_n3_inputMessage_text
}

typeScreen_n3_inputMessage_text : TextRuns {
    runs = [typeScreen_n3_inputMessage_text_r0]
}

typeScreen_n3_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

typeScreen_n4 : Body {
    form = Call
    call = typeScreen_n4_call
}

typeScreen_n4_call : Call {
    component = ui::kit::kitStack
    arguments = [typeScreen_n4_a_id]
    slots = [typeScreen_n4_children]
}

typeScreen_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

typeScreen_n4_children : SlotFill {
    slot = "children"
    content = [typeScreen_n5, typeScreen_n7]
}

typeScreen_n5 : Body {
    form = Choose
    choose = typeScreen_n5_choose
}

typeScreen_n5_choose : Choose {
    predicate = typeScreen_n5_test
    thenBody = typeScreen_n6
}

typeScreen_n5_test : Binding {
    expression = "list.phase == Failed"
    resultType = "Bool"
    dependencies = ["list.phase"]
}

typeScreen_n6 : Body {
    form = Call
    call = typeScreen_n6_call
}

typeScreen_n6_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [typeScreen_n6_a_id]
    slots = [typeScreen_n6_children]
}

typeScreen_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

typeScreen_n6_children : SlotFill {
    slot = "children"
    content = [typeScreen_n6_text]
}

typeScreen_n6_text : Body {
    form = TextRuns
    runs = typeScreen_n6_runs
}

typeScreen_n6_runs : TextRuns {
    runs = [typeScreen_n6_r0, typeScreen_n6_r1, typeScreen_n6_r2, typeScreen_n6_r3]
}

typeScreen_n6_r0 : Run {
    form = Literal
    literal = "Could not read "
}

typeScreen_n6_r1 : Run {
    form = Binding
    binding = typeScreen_n6_r1_v
}

typeScreen_n6_r1_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n6_r2 : Run {
    form = Literal
    literal = ": "
}

typeScreen_n6_r3 : Run {
    form = Binding
    binding = typeScreen_n6_r3_v
}

typeScreen_n6_r3_v : Binding {
    expression = "list.error"
    dependencies = ["list.error"]
}

typeScreen_n7 : Body {
    form = Call
    call = typeScreen_n7_call
}

typeScreen_n7_call : Call {
    component = ui::kit::kitCardGrid
    arguments = [typeScreen_n7_a_id, typeScreen_n7_a_label]
    slots = [typeScreen_n7_children]
}

typeScreen_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances"
}

typeScreen_n7_a_label : Argument {
    parameter = "label"
    form = Binding
    value = typeScreen_n7_a_label_v
}

typeScreen_n7_a_label_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n7_children : SlotFill {
    slot = "children"
    content = [typeScreen_n8]
}

typeScreen_n8 : Body {
    form = Repeat
    repeat = typeScreen_n8_repeat
}

typeScreen_n8_repeat : Repeat {
    collection = typeScreen_n8_of
    item = "instance"
    key = typeScreen_n9_key
    body = typeScreen_n9
}

typeScreen_n8_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

typeScreen_n9_key : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

typeScreen_n9 : Body {
    form = Call
    call = typeScreen_n9_call
}

typeScreen_n9_call : Call {
    component = instanceView
    arguments = [typeScreen_n9_a_type, typeScreen_n9_a_instance]
}

typeScreen_n9_a_type : Argument {
    parameter = "type"
    form = Binding
    value = typeScreen_n9_a_type_v
}

typeScreen_n9_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

typeScreen_n9_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = typeScreen_n9_a_instance_v
}

typeScreen_n9_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}
