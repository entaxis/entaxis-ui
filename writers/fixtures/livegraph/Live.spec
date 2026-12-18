spec 0.1

package livegraph

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Run, SlotFill, TextRuns}

# The machine of one type drawn from the graph its simulation answers at run time, from the route _/machine/{type}/live, with its state, enabled transitions, last step and the transitions whose guard is undecided or failed marked; the runtime places the graph with the layout library's wasm module whenever the graph changes.
live : Component {
    symbol = "Live"
    parameters = [live_p_title]
    body = live_n0
}

live_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

live_n0 : Body {
    form = Call
    call = live_n0_call
}

live_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [live_n0_a_id]
    slots = [live_n0_children]
}

live_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

live_n0_children : SlotFill {
    slot = "children"
    content = [live_n1, live_n2]
}

live_n1 : Body {
    form = Call
    call = live_n1_call
}

live_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [live_n1_a_id]
    slots = [live_n1_children]
}

live_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

live_n1_children : SlotFill {
    slot = "children"
    content = [live_n1_text]
}

live_n1_text : Body {
    form = TextRuns
    runs = live_n1_runs
}

live_n1_runs : TextRuns {
    runs = [live_n1_r0]
}

live_n1_r0 : Run {
    form = Binding
    binding = live_n1_r0_v
}

live_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

live_n2 : Body {
    form = Query
    query = live_n2_query
}

live_n2_query : Query {
    source = liveSim
    arguments = [live_n2_a_type]
    as = "sim"
    body = live_n3
    messages = [live_n2_httpMessage, live_n2_httpTextMessage, live_n2_httpEmptyMessage, live_n2_networkMessage, live_n2_answerMessage, live_n2_inputMessage]
}

live_n2_a_type : Argument {
    parameter = "type"
    form = Literal
    literal = "Article"
}

live_n2_httpMessage : MessageText {
    code = "http"
    text = live_n2_httpMessage_text
}

live_n2_httpMessage_text : TextRuns {
    runs = [live_n2_httpMessage_text_r0]
}

live_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

live_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = live_n2_httpTextMessage_text
}

live_n2_httpTextMessage_text : TextRuns {
    runs = [live_n2_httpTextMessage_text_r0]
}

live_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

live_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = live_n2_httpEmptyMessage_text
}

live_n2_httpEmptyMessage_text : TextRuns {
    runs = [live_n2_httpEmptyMessage_text_r0]
}

live_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

live_n2_networkMessage : MessageText {
    code = "network"
    text = live_n2_networkMessage_text
}

live_n2_networkMessage_text : TextRuns {
    runs = [live_n2_networkMessage_text_r0]
}

live_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

live_n2_answerMessage : MessageText {
    code = "answer"
    text = live_n2_answerMessage_text
}

live_n2_answerMessage_text : TextRuns {
    runs = [live_n2_answerMessage_text_r0]
}

live_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

live_n2_inputMessage : MessageText {
    code = "input"
    text = live_n2_inputMessage_text
}

live_n2_inputMessage_text : TextRuns {
    runs = [live_n2_inputMessage_text_r0]
}

live_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

live_n3 : Body {
    form = Call
    call = live_n3_call
}

live_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [live_n3_a_id]
    slots = [live_n3_children]
}

live_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

live_n3_children : SlotFill {
    slot = "children"
    content = [live_n4, live_n6]
}

live_n4 : Body {
    form = Choose
    choose = live_n4_choose
}

live_n4_choose : Choose {
    predicate = live_n4_test
    thenBody = live_n5
}

live_n4_test : Binding {
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

live_n5 : Body {
    form = Call
    call = live_n5_call
}

live_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [live_n5_a_id]
    slots = [live_n5_children]
}

live_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
}

live_n5_children : SlotFill {
    slot = "children"
    content = [live_n5_text]
}

live_n5_text : Body {
    form = TextRuns
    runs = live_n5_runs
}

live_n5_runs : TextRuns {
    runs = [live_n5_r0, live_n5_r1]
}

live_n5_r0 : Run {
    form = Literal
    literal = "Could not simulate the article: "
}

live_n5_r1 : Run {
    form = Binding
    binding = live_n5_r1_v
}

live_n5_r1_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

live_n6 : Body {
    form = Call
    call = live_n6_call
}

live_n6_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [live_n6_a_id, live_n6_a_label, live_n6_a_graph, live_n6_a_current, live_n6_a_enabled, live_n6_a_taken, live_n6_a_maybe, live_n6_a_failing]
}

live_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "graph"
}

live_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Article"
}

live_n6_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = live_n6_a_graph_v
}

live_n6_a_graph_v : Binding {
    expression = "sim.data.graph"
    dependencies = ["sim.data.graph"]
}

live_n6_a_current : Argument {
    parameter = "current"
    form = Binding
    value = live_n6_a_current_v
}

live_n6_a_current_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}

live_n6_a_enabled : Argument {
    parameter = "enabled"
    form = Binding
    value = live_n6_a_enabled_v
}

live_n6_a_enabled_v : Binding {
    expression = "sim.data.enabled"
    dependencies = ["sim.data.enabled"]
}

live_n6_a_taken : Argument {
    parameter = "taken"
    form = Binding
    value = live_n6_a_taken_v
}

live_n6_a_taken_v : Binding {
    expression = "sim.data.taken"
    dependencies = ["sim.data.taken"]
}

live_n6_a_maybe : Argument {
    parameter = "maybe"
    form = Binding
    value = live_n6_a_maybe_v
}

live_n6_a_maybe_v : Binding {
    expression = "sim.data.maybe"
    dependencies = ["sim.data.maybe"]
}

live_n6_a_failing : Argument {
    parameter = "failing"
    form = Binding
    value = live_n6_a_failing_v
}

live_n6_a_failing_v : Binding {
    expression = "sim.data.failing"
    dependencies = ["sim.data.failing"]
}
