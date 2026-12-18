spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Parameter, Query, Run, SlotFill, TextRuns}

# One actor of a page that shares a program run with another, its name, the run's answer to a read with the POSTs it took, and a form that posts to it; both requests go to the run's listener.
actor : Component {
    symbol = "Actor"
    parameters = [actor_p_id, actor_p_name]
    body = actor_n0
}

actor_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

actor_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

actor_n0 : Body {
    form = Call
    call = actor_n0_call
}

actor_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [actor_n0_a_id]
    slots = [actor_n0_children]
}

actor_n0_a_id : Argument {
    parameter = "id"
    form = Binding
    value = actor_n0_a_id_v
}

actor_n0_a_id_v : Binding {
    expression = "id"
    dependencies = ["id"]
}

actor_n0_children : SlotFill {
    slot = "children"
    content = [actor_n1, actor_n2, actor_n8]
}

actor_n1 : Body {
    form = Call
    call = actor_n1_call
}

actor_n1_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [actor_n1_a_id, actor_n1_a_level]
    slots = [actor_n1_children]
}

actor_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

actor_n1_a_level : Argument {
    parameter = "level"
    form = Binding
    value = actor_n1_a_level_v
}

actor_n1_a_level_v : Binding {
    expression = "2"
}

actor_n1_children : SlotFill {
    slot = "children"
    content = [actor_n1_text]
}

actor_n1_text : Body {
    form = TextRuns
    runs = actor_n1_runs
}

actor_n1_runs : TextRuns {
    runs = [actor_n1_r0]
}

actor_n1_r0 : Run {
    form = Binding
    binding = actor_n1_r0_v
}

actor_n1_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

actor_n2 : Body {
    form = Query
    query = actor_n2_query
}

actor_n2_query : Query {
    source = items
    as = "items"
    body = actor_n3
    messages = [actor_n2_httpMessage, actor_n2_httpTextMessage, actor_n2_httpEmptyMessage, actor_n2_networkMessage, actor_n2_answerMessage, actor_n2_inputMessage]
}

actor_n2_httpMessage : MessageText {
    code = "http"
    text = actor_n2_httpMessage_text
}

actor_n2_httpMessage_text : TextRuns {
    runs = [actor_n2_httpMessage_text_r0]
}

actor_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

actor_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = actor_n2_httpTextMessage_text
}

actor_n2_httpTextMessage_text : TextRuns {
    runs = [actor_n2_httpTextMessage_text_r0]
}

actor_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

actor_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = actor_n2_httpEmptyMessage_text
}

actor_n2_httpEmptyMessage_text : TextRuns {
    runs = [actor_n2_httpEmptyMessage_text_r0]
}

actor_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

actor_n2_networkMessage : MessageText {
    code = "network"
    text = actor_n2_networkMessage_text
}

actor_n2_networkMessage_text : TextRuns {
    runs = [actor_n2_networkMessage_text_r0]
}

actor_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

actor_n2_answerMessage : MessageText {
    code = "answer"
    text = actor_n2_answerMessage_text
}

actor_n2_answerMessage_text : TextRuns {
    runs = [actor_n2_answerMessage_text_r0]
}

actor_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

actor_n2_inputMessage : MessageText {
    code = "input"
    text = actor_n2_inputMessage_text
}

actor_n2_inputMessage_text : TextRuns {
    runs = [actor_n2_inputMessage_text_r0]
}

actor_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

actor_n3 : Body {
    form = Call
    call = actor_n3_call
}

actor_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [actor_n3_a_id]
    slots = [actor_n3_children]
}

actor_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read"
}

actor_n3_children : SlotFill {
    slot = "children"
    content = [actor_n4, actor_n5, actor_n7]
}

actor_n4 : Body {
    form = Call
    call = actor_n4_call
}

actor_n4_call : Call {
    component = ui::kit::kitStatus
    arguments = [actor_n4_a_id]
    slots = [actor_n4_children]
}

actor_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "phase"
}

actor_n4_children : SlotFill {
    slot = "children"
    content = [actor_n4_text]
}

actor_n4_text : Body {
    form = TextRuns
    runs = actor_n4_runs
}

actor_n4_runs : TextRuns {
    runs = [actor_n4_r0]
}

actor_n4_r0 : Run {
    form = Binding
    binding = actor_n4_r0_v
}

actor_n4_r0_v : Binding {
    expression = "items.phase"
    dependencies = ["items.phase"]
}

actor_n5 : Body {
    form = Choose
    choose = actor_n5_choose
}

actor_n5_choose : Choose {
    predicate = actor_n5_test
    thenBody = actor_n6
}

actor_n5_test : Binding {
    expression = "items.phase == Failed"
    resultType = "Bool"
    dependencies = ["items.phase"]
}

actor_n6 : Body {
    form = Call
    call = actor_n6_call
}

actor_n6_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [actor_n6_a_id]
    slots = [actor_n6_children]
}

actor_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

actor_n6_children : SlotFill {
    slot = "children"
    content = [actor_n6_text]
}

actor_n6_text : Body {
    form = TextRuns
    runs = actor_n6_runs
}

actor_n6_runs : TextRuns {
    runs = [actor_n6_r0]
}

actor_n6_r0 : Run {
    form = Binding
    binding = actor_n6_r0_v
}

actor_n6_r0_v : Binding {
    expression = "items.error"
    dependencies = ["items.error"]
}

actor_n7 : Body {
    form = Call
    call = actor_n7_call
}

actor_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [actor_n7_a_id]
    slots = [actor_n7_children]
}

actor_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "posts"
}

actor_n7_children : SlotFill {
    slot = "children"
    content = [actor_n7_text]
}

actor_n7_text : Body {
    form = TextRuns
    runs = actor_n7_runs
}

actor_n7_runs : TextRuns {
    runs = [actor_n7_r0, actor_n7_r1]
}

actor_n7_r0 : Run {
    form = Literal
    literal = "posts "
}

actor_n7_r1 : Run {
    form = Binding
    binding = actor_n7_r1_v
}

actor_n7_r1_v : Binding {
    expression = "items.data.posts"
    dependencies = ["items.data.posts"]
}

actor_n8 : Body {
    form = Call
    call = actor_n8_call
}

actor_n8_call : Call {
    component = ui::kit::kitForm
    arguments = [actor_n8_a_id, actor_n8_a_label, actor_n8_a_httpMessage, actor_n8_a_httpTextMessage, actor_n8_a_httpEmptyMessage, actor_n8_a_networkMessage, actor_n8_a_answerMessage, actor_n8_a_inputMessage, actor_n8_a_timeoutMessage]
    slots = [actor_n8_children]
    as = "form"
    events = [actor_n8_submit]
}

actor_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "add"
}

actor_n8_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Add"
}

actor_n8_a_httpMessage : Argument {
    parameter = "httpMessage"
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

actor_n8_a_httpTextMessage : Argument {
    parameter = "httpTextMessage"
    form = Literal
    literal = "HTTP {status}: {text}"
}

actor_n8_a_httpEmptyMessage : Argument {
    parameter = "httpEmptyMessage"
    form = Literal
    literal = "HTTP {status}"
}

actor_n8_a_networkMessage : Argument {
    parameter = "networkMessage"
    form = Literal
    literal = "network: {reason}"
}

actor_n8_a_answerMessage : Argument {
    parameter = "answerMessage"
    form = Literal
    literal = "bad answer: {detail}"
}

actor_n8_a_inputMessage : Argument {
    parameter = "inputMessage"
    form = Literal
    literal = "bad input: {detail}"
}

actor_n8_a_timeoutMessage : Argument {
    parameter = "timeoutMessage"
    form = Literal
    literal = "no answer"
}

actor_n8_submit : EventBinding {
    event = Submit
    action = addItem
    arguments = [actor_n8_x_args]
    concurrency = Exclusive
}

actor_n8_x_args : Argument {
    parameter = "args"
    form = Binding
    value = actor_n8_x_args_v
}

actor_n8_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

actor_n8_children : SlotFill {
    slot = "children"
    content = [actor_n9, actor_n10, actor_n11]
}

actor_n9 : Body {
    form = Call
    call = actor_n9_call
}

actor_n9_call : Call {
    component = ui::kit::kitTextField
    arguments = [actor_n9_a_id, actor_n9_a_name, actor_n9_a_label, actor_n9_a_required]
    slots = [actor_n9_children]
}

actor_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

actor_n9_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "text"
}

actor_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Text"
}

actor_n9_a_required : Argument {
    parameter = "required"
    form = Binding
    value = actor_n9_a_required_v
}

actor_n9_a_required_v : Binding {
    expression = "false"
}

actor_n9_children : SlotFill {
    slot = "children"
    content = [actor_n9_text]
}

actor_n9_text : Body {
    form = TextRuns
    runs = actor_n9_runs
}

actor_n9_runs : TextRuns {
    runs = [actor_n9_r0]
}

actor_n9_r0 : Run {
    form = Literal
    literal = "Text"
}

actor_n10 : Body {
    form = Call
    call = actor_n10_call
}

actor_n10_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [actor_n10_a_id]
    slots = [actor_n10_children]
}

actor_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "send"
}

actor_n10_children : SlotFill {
    slot = "children"
    content = [actor_n10_text]
}

actor_n10_text : Body {
    form = TextRuns
    runs = actor_n10_runs
}

actor_n10_runs : TextRuns {
    runs = [actor_n10_r0]
}

actor_n10_r0 : Run {
    form = Literal
    literal = "Send"
}

actor_n11 : Body {
    form = Choose
    choose = actor_n11_choose
}

actor_n11_choose : Choose {
    predicate = actor_n11_test
    thenBody = actor_n12
}

actor_n11_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

actor_n12 : Body {
    form = Call
    call = actor_n12_call
}

actor_n12_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [actor_n12_a_id]
    slots = [actor_n12_children]
}

actor_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "send-error"
}

actor_n12_children : SlotFill {
    slot = "children"
    content = [actor_n12_text]
}

actor_n12_text : Body {
    form = TextRuns
    runs = actor_n12_runs
}

actor_n12_runs : TextRuns {
    runs = [actor_n12_r0]
}

actor_n12_r0 : Run {
    form = Binding
    binding = actor_n12_r0_v
}

actor_n12_r0_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}
