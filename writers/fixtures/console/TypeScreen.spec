spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# One service type, its declaration from the model and its instances from the service, read from spec-service/4 when the service is built from spec-model/2; the messages of a failed read name its status, code, reason or detail.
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
    form = Choose
    choose = typeScreen_n3_choose
}

typeScreen_n3_choose : Choose {
    predicate = typeScreen_n3_test
    thenBody = typeScreen_n4
    elseBody = typeScreen_n11
}

typeScreen_n3_test : Binding {
    expression = "type.model == SpecModel2"
    resultType = "Bool"
    dependencies = ["type.model"]
}

typeScreen_n4 : Body {
    form = Query
    query = typeScreen_n4_query
}

typeScreen_n4_query : Query {
    source = instances4
    arguments = [typeScreen_n4_a_collection]
    as = "list"
    body = typeScreen_n5
    messages = [typeScreen_n4_httpMessage, typeScreen_n4_httpTextMessage, typeScreen_n4_httpEmptyMessage, typeScreen_n4_networkMessage, typeScreen_n4_answerMessage, typeScreen_n4_inputMessage]
}

typeScreen_n4_a_collection : Argument {
    parameter = "collection"
    form = Binding
    value = typeScreen_n4_a_collection_v
}

typeScreen_n4_a_collection_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n4_httpMessage : MessageText {
    code = "http"
    text = typeScreen_n4_httpMessage_text
}

typeScreen_n4_httpMessage_text : TextRuns {
    runs = [typeScreen_n4_httpMessage_text_r0]
}

typeScreen_n4_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

typeScreen_n4_httpTextMessage : MessageText {
    code = "httpText"
    text = typeScreen_n4_httpTextMessage_text
}

typeScreen_n4_httpTextMessage_text : TextRuns {
    runs = [typeScreen_n4_httpTextMessage_text_r0]
}

typeScreen_n4_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

typeScreen_n4_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = typeScreen_n4_httpEmptyMessage_text
}

typeScreen_n4_httpEmptyMessage_text : TextRuns {
    runs = [typeScreen_n4_httpEmptyMessage_text_r0]
}

typeScreen_n4_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

typeScreen_n4_networkMessage : MessageText {
    code = "network"
    text = typeScreen_n4_networkMessage_text
}

typeScreen_n4_networkMessage_text : TextRuns {
    runs = [typeScreen_n4_networkMessage_text_r0]
}

typeScreen_n4_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

typeScreen_n4_answerMessage : MessageText {
    code = "answer"
    text = typeScreen_n4_answerMessage_text
}

typeScreen_n4_answerMessage_text : TextRuns {
    runs = [typeScreen_n4_answerMessage_text_r0]
}

typeScreen_n4_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

typeScreen_n4_inputMessage : MessageText {
    code = "input"
    text = typeScreen_n4_inputMessage_text
}

typeScreen_n4_inputMessage_text : TextRuns {
    runs = [typeScreen_n4_inputMessage_text_r0]
}

typeScreen_n4_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

typeScreen_n5 : Body {
    form = Call
    call = typeScreen_n5_call
}

typeScreen_n5_call : Call {
    component = ui::kit::kitStack
    arguments = [typeScreen_n5_a_id]
    slots = [typeScreen_n5_children]
}

typeScreen_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

typeScreen_n5_children : SlotFill {
    slot = "children"
    content = [typeScreen_n6, typeScreen_n8]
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
    expression = "list.phase == Failed"
    resultType = "Bool"
    dependencies = ["list.phase"]
}

typeScreen_n7 : Body {
    form = Call
    call = typeScreen_n7_call
}

typeScreen_n7_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [typeScreen_n7_a_id]
    slots = [typeScreen_n7_children]
}

typeScreen_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

typeScreen_n7_children : SlotFill {
    slot = "children"
    content = [typeScreen_n7_text]
}

typeScreen_n7_text : Body {
    form = TextRuns
    runs = typeScreen_n7_runs
}

typeScreen_n7_runs : TextRuns {
    runs = [typeScreen_n7_r0, typeScreen_n7_r1, typeScreen_n7_r2, typeScreen_n7_r3]
}

typeScreen_n7_r0 : Run {
    form = Literal
    literal = "Could not read "
}

typeScreen_n7_r1 : Run {
    form = Binding
    binding = typeScreen_n7_r1_v
}

typeScreen_n7_r1_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n7_r2 : Run {
    form = Literal
    literal = ": "
}

typeScreen_n7_r3 : Run {
    form = Binding
    binding = typeScreen_n7_r3_v
}

typeScreen_n7_r3_v : Binding {
    expression = "list.error"
    dependencies = ["list.error"]
}

typeScreen_n8 : Body {
    form = Call
    call = typeScreen_n8_call
}

typeScreen_n8_call : Call {
    component = ui::kit::kitCollection
    arguments = [typeScreen_n8_a_id, typeScreen_n8_a_label]
    slots = [typeScreen_n8_children]
}

typeScreen_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances"
}

typeScreen_n8_a_label : Argument {
    parameter = "label"
    form = Binding
    value = typeScreen_n8_a_label_v
}

typeScreen_n8_a_label_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n8_children : SlotFill {
    slot = "children"
    content = [typeScreen_n9]
}

typeScreen_n9 : Body {
    form = Repeat
    repeat = typeScreen_n9_repeat
}

typeScreen_n9_repeat : Repeat {
    collection = typeScreen_n9_of
    item = "instance"
    key = typeScreen_n10_key
    body = typeScreen_n10
}

typeScreen_n9_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

typeScreen_n10_key : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

typeScreen_n10 : Body {
    form = Call
    call = typeScreen_n10_call
}

typeScreen_n10_call : Call {
    component = instanceView4
    arguments = [typeScreen_n10_a_type, typeScreen_n10_a_instance]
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

typeScreen_n10_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = typeScreen_n10_a_instance_v
}

typeScreen_n10_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

typeScreen_n11 : Body {
    form = Query
    query = typeScreen_n11_query
}

typeScreen_n11_query : Query {
    source = instances
    arguments = [typeScreen_n11_a_collection]
    as = "list"
    body = typeScreen_n12
    messages = [typeScreen_n11_httpMessage, typeScreen_n11_httpTextMessage, typeScreen_n11_httpEmptyMessage, typeScreen_n11_networkMessage, typeScreen_n11_answerMessage, typeScreen_n11_inputMessage]
}

typeScreen_n11_a_collection : Argument {
    parameter = "collection"
    form = Binding
    value = typeScreen_n11_a_collection_v
}

typeScreen_n11_a_collection_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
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
    content = [typeScreen_n13, typeScreen_n15]
}

typeScreen_n13 : Body {
    form = Choose
    choose = typeScreen_n13_choose
}

typeScreen_n13_choose : Choose {
    predicate = typeScreen_n13_test
    thenBody = typeScreen_n14
}

typeScreen_n13_test : Binding {
    expression = "list.phase == Failed"
    resultType = "Bool"
    dependencies = ["list.phase"]
}

typeScreen_n14 : Body {
    form = Call
    call = typeScreen_n14_call
}

typeScreen_n14_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [typeScreen_n14_a_id]
    slots = [typeScreen_n14_children]
}

typeScreen_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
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
    runs = [typeScreen_n14_r0, typeScreen_n14_r1, typeScreen_n14_r2, typeScreen_n14_r3]
}

typeScreen_n14_r0 : Run {
    form = Literal
    literal = "Could not read "
}

typeScreen_n14_r1 : Run {
    form = Binding
    binding = typeScreen_n14_r1_v
}

typeScreen_n14_r1_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n14_r2 : Run {
    form = Literal
    literal = ": "
}

typeScreen_n14_r3 : Run {
    form = Binding
    binding = typeScreen_n14_r3_v
}

typeScreen_n14_r3_v : Binding {
    expression = "list.error"
    dependencies = ["list.error"]
}

typeScreen_n15 : Body {
    form = Call
    call = typeScreen_n15_call
}

typeScreen_n15_call : Call {
    component = ui::kit::kitCollection
    arguments = [typeScreen_n15_a_id, typeScreen_n15_a_label]
    slots = [typeScreen_n15_children]
}

typeScreen_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances"
}

typeScreen_n15_a_label : Argument {
    parameter = "label"
    form = Binding
    value = typeScreen_n15_a_label_v
}

typeScreen_n15_a_label_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

typeScreen_n15_children : SlotFill {
    slot = "children"
    content = [typeScreen_n16]
}

typeScreen_n16 : Body {
    form = Repeat
    repeat = typeScreen_n16_repeat
}

typeScreen_n16_repeat : Repeat {
    collection = typeScreen_n16_of
    item = "instance"
    key = typeScreen_n17_key
    body = typeScreen_n17
}

typeScreen_n16_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

typeScreen_n17_key : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

typeScreen_n17 : Body {
    form = Call
    call = typeScreen_n17_call
}

typeScreen_n17_call : Call {
    component = instanceView
    arguments = [typeScreen_n17_a_type, typeScreen_n17_a_instance]
}

typeScreen_n17_a_type : Argument {
    parameter = "type"
    form = Binding
    value = typeScreen_n17_a_type_v
}

typeScreen_n17_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

typeScreen_n17_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = typeScreen_n17_a_instance_v
}

typeScreen_n17_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}
