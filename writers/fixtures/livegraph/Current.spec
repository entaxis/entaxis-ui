spec 0.1

package livegraph

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Run, SlotFill, TextRuns}

# The machine of one type drawn from the graph its simulation answers at run time, from the route _/machine/{type}/live, with its state marked and its transitions not, the enabled and the taken ones left out of the call; the runtime places the graph with the layout library's wasm module whenever the graph changes.
current : Component {
    symbol = "Current"
    parameters = [current_p_title]
    body = current_n0
}

current_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

current_n0 : Body {
    form = Call
    call = current_n0_call
}

current_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [current_n0_a_id]
    slots = [current_n0_children]
}

current_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "current"
}

current_n0_children : SlotFill {
    slot = "children"
    content = [current_n1, current_n2]
}

current_n1 : Body {
    form = Call
    call = current_n1_call
}

current_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [current_n1_a_id]
    slots = [current_n1_children]
}

current_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

current_n1_children : SlotFill {
    slot = "children"
    content = [current_n1_text]
}

current_n1_text : Body {
    form = TextRuns
    runs = current_n1_runs
}

current_n1_runs : TextRuns {
    runs = [current_n1_r0]
}

current_n1_r0 : Run {
    form = Binding
    binding = current_n1_r0_v
}

current_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

current_n2 : Body {
    form = Query
    query = current_n2_query
}

current_n2_query : Query {
    source = liveSim
    arguments = [current_n2_a_type]
    as = "sim"
    body = current_n3
    messages = [current_n2_httpMessage, current_n2_httpTextMessage, current_n2_httpEmptyMessage, current_n2_networkMessage, current_n2_answerMessage, current_n2_inputMessage]
}

current_n2_a_type : Argument {
    parameter = "type"
    form = Literal
    literal = "Article"
}

current_n2_httpMessage : MessageText {
    code = "http"
    text = current_n2_httpMessage_text
}

current_n2_httpMessage_text : TextRuns {
    runs = [current_n2_httpMessage_text_r0]
}

current_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

current_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = current_n2_httpTextMessage_text
}

current_n2_httpTextMessage_text : TextRuns {
    runs = [current_n2_httpTextMessage_text_r0]
}

current_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

current_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = current_n2_httpEmptyMessage_text
}

current_n2_httpEmptyMessage_text : TextRuns {
    runs = [current_n2_httpEmptyMessage_text_r0]
}

current_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

current_n2_networkMessage : MessageText {
    code = "network"
    text = current_n2_networkMessage_text
}

current_n2_networkMessage_text : TextRuns {
    runs = [current_n2_networkMessage_text_r0]
}

current_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

current_n2_answerMessage : MessageText {
    code = "answer"
    text = current_n2_answerMessage_text
}

current_n2_answerMessage_text : TextRuns {
    runs = [current_n2_answerMessage_text_r0]
}

current_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

current_n2_inputMessage : MessageText {
    code = "input"
    text = current_n2_inputMessage_text
}

current_n2_inputMessage_text : TextRuns {
    runs = [current_n2_inputMessage_text_r0]
}

current_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

current_n3 : Body {
    form = Call
    call = current_n3_call
}

current_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [current_n3_a_id]
    slots = [current_n3_children]
}

current_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

current_n3_children : SlotFill {
    slot = "children"
    content = [current_n4, current_n6]
}

current_n4 : Body {
    form = Choose
    choose = current_n4_choose
}

current_n4_choose : Choose {
    predicate = current_n4_test
    thenBody = current_n5
}

current_n4_test : Binding {
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

current_n5 : Body {
    form = Call
    call = current_n5_call
}

current_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [current_n5_a_id]
    slots = [current_n5_children]
}

current_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
}

current_n5_children : SlotFill {
    slot = "children"
    content = [current_n5_text]
}

current_n5_text : Body {
    form = TextRuns
    runs = current_n5_runs
}

current_n5_runs : TextRuns {
    runs = [current_n5_r0, current_n5_r1]
}

current_n5_r0 : Run {
    form = Literal
    literal = "Could not simulate the article: "
}

current_n5_r1 : Run {
    form = Binding
    binding = current_n5_r1_v
}

current_n5_r1_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

current_n6 : Body {
    form = Call
    call = current_n6_call
}

current_n6_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [current_n6_a_id, current_n6_a_label, current_n6_a_graph, current_n6_a_current]
}

current_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "graph"
}

current_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Article"
}

current_n6_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = current_n6_a_graph_v
}

current_n6_a_graph_v : Binding {
    expression = "sim.data.graph"
    dependencies = ["sim.data.graph"]
}

current_n6_a_current : Argument {
    parameter = "current"
    form = Binding
    value = current_n6_a_current_v
}

current_n6_a_current_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}
