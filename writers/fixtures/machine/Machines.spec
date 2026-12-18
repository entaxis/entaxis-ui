spec 0.1

package machine

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The machine of each type a service serves, drawn when the page is built from the service's model, its state, enabled transitions, last step and the transitions whose guard is undecided or failed marked from a simulation the page reads from its route _/machine/{type}. A type without a machine has no state field and shows nothing.
machines : Component {
    symbol = "Machines"
    parameters = [machines_p_title, machines_p_service]
    body = machines_n0
}

machines_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

machines_p_service : Parameter {
    name = "service"
    valueType = "ui::Service"
}

machines_n0 : Body {
    form = Call
    call = machines_n0_call
}

machines_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [machines_n0_a_id]
    slots = [machines_n0_children]
}

machines_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "machines"
}

machines_n0_children : SlotFill {
    slot = "children"
    content = [machines_n1, machines_n2]
}

machines_n1 : Body {
    form = Call
    call = machines_n1_call
}

machines_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [machines_n1_a_id]
    slots = [machines_n1_children]
}

machines_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

machines_n1_children : SlotFill {
    slot = "children"
    content = [machines_n1_text]
}

machines_n1_text : Body {
    form = TextRuns
    runs = machines_n1_runs
}

machines_n1_runs : TextRuns {
    runs = [machines_n1_r0]
}

machines_n1_r0 : Run {
    form = Binding
    binding = machines_n1_r0_v
}

machines_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

machines_n2 : Body {
    form = Repeat
    repeat = machines_n2_repeat
}

machines_n2_repeat : Repeat {
    collection = machines_n2_of
    item = "t"
    key = machines_n3_key
    body = machines_n3
}

machines_n2_of : Binding {
    expression = "service.types"
    resultType = "List"
    dependencies = ["service.types"]
}

machines_n3_key : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

machines_n3 : Body {
    form = Call
    call = machines_n3_call
}

machines_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [machines_n3_a_id]
    slots = [machines_n3_children]
}

machines_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

machines_n3_children : SlotFill {
    slot = "children"
    content = [machines_n4]
}

machines_n4 : Body {
    form = Choose
    choose = machines_n4_choose
}

machines_n4_choose : Choose {
    predicate = machines_n4_test
    thenBody = machines_n5
}

machines_n4_test : Binding {
    expression = "t.stateField != \"\""
    resultType = "Bool"
    dependencies = ["t.stateField"]
}

machines_n5 : Body {
    form = Call
    call = machines_n5_call
}

machines_n5_call : Call {
    component = ui::kit::kitStack
    arguments = [machines_n5_a_id]
    slots = [machines_n5_children]
}

machines_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "machine"
}

machines_n5_children : SlotFill {
    slot = "children"
    content = [machines_n6, machines_n7]
}

machines_n6 : Body {
    form = Call
    call = machines_n6_call
}

machines_n6_call : Call {
    component = ui::kit::kitSubheading
    arguments = [machines_n6_a_id]
    slots = [machines_n6_children]
}

machines_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

machines_n6_children : SlotFill {
    slot = "children"
    content = [machines_n6_text]
}

machines_n6_text : Body {
    form = TextRuns
    runs = machines_n6_runs
}

machines_n6_runs : TextRuns {
    runs = [machines_n6_r0]
}

machines_n6_r0 : Run {
    form = Binding
    binding = machines_n6_r0_v
}

machines_n6_r0_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

machines_n7 : Body {
    form = Query
    query = machines_n7_query
}

machines_n7_query : Query {
    source = machineSim
    arguments = [machines_n7_a_type]
    as = "sim"
    body = machines_n8
    messages = [machines_n7_httpMessage, machines_n7_httpTextMessage, machines_n7_httpEmptyMessage, machines_n7_networkMessage, machines_n7_answerMessage, machines_n7_inputMessage]
}

machines_n7_a_type : Argument {
    parameter = "type"
    form = Binding
    value = machines_n7_a_type_v
}

machines_n7_a_type_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

machines_n7_httpMessage : MessageText {
    code = "http"
    text = machines_n7_httpMessage_text
}

machines_n7_httpMessage_text : TextRuns {
    runs = [machines_n7_httpMessage_text_r0]
}

machines_n7_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

machines_n7_httpTextMessage : MessageText {
    code = "httpText"
    text = machines_n7_httpTextMessage_text
}

machines_n7_httpTextMessage_text : TextRuns {
    runs = [machines_n7_httpTextMessage_text_r0]
}

machines_n7_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

machines_n7_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = machines_n7_httpEmptyMessage_text
}

machines_n7_httpEmptyMessage_text : TextRuns {
    runs = [machines_n7_httpEmptyMessage_text_r0]
}

machines_n7_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

machines_n7_networkMessage : MessageText {
    code = "network"
    text = machines_n7_networkMessage_text
}

machines_n7_networkMessage_text : TextRuns {
    runs = [machines_n7_networkMessage_text_r0]
}

machines_n7_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

machines_n7_answerMessage : MessageText {
    code = "answer"
    text = machines_n7_answerMessage_text
}

machines_n7_answerMessage_text : TextRuns {
    runs = [machines_n7_answerMessage_text_r0]
}

machines_n7_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

machines_n7_inputMessage : MessageText {
    code = "input"
    text = machines_n7_inputMessage_text
}

machines_n7_inputMessage_text : TextRuns {
    runs = [machines_n7_inputMessage_text_r0]
}

machines_n7_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

machines_n8 : Body {
    form = Call
    call = machines_n8_call
}

machines_n8_call : Call {
    component = ui::kit::kitStack
    arguments = [machines_n8_a_id]
    slots = [machines_n8_children]
}

machines_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

machines_n8_children : SlotFill {
    slot = "children"
    content = [machines_n9, machines_n11]
}

machines_n9 : Body {
    form = Choose
    choose = machines_n9_choose
}

machines_n9_choose : Choose {
    predicate = machines_n9_test
    thenBody = machines_n10
}

machines_n9_test : Binding {
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

machines_n10 : Body {
    form = Call
    call = machines_n10_call
}

machines_n10_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [machines_n10_a_id]
    slots = [machines_n10_children]
}

machines_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
}

machines_n10_children : SlotFill {
    slot = "children"
    content = [machines_n10_text]
}

machines_n10_text : Body {
    form = TextRuns
    runs = machines_n10_runs
}

machines_n10_runs : TextRuns {
    runs = [machines_n10_r0, machines_n10_r1, machines_n10_r2, machines_n10_r3]
}

machines_n10_r0 : Run {
    form = Literal
    literal = "Could not simulate "
}

machines_n10_r1 : Run {
    form = Binding
    binding = machines_n10_r1_v
}

machines_n10_r1_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

machines_n10_r2 : Run {
    form = Literal
    literal = ": "
}

machines_n10_r3 : Run {
    form = Binding
    binding = machines_n10_r3_v
}

machines_n10_r3_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

machines_n11 : Body {
    form = Call
    call = machines_n11_call
}

machines_n11_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [machines_n11_a_id, machines_n11_a_label, machines_n11_a_graph, machines_n11_a_current, machines_n11_a_enabled, machines_n11_a_taken, machines_n11_a_maybe, machines_n11_a_failing]
}

machines_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "graph"
}

machines_n11_a_label : Argument {
    parameter = "label"
    form = Binding
    value = machines_n11_a_label_v
}

machines_n11_a_label_v : Binding {
    expression = "t.name"
    dependencies = ["t.name"]
}

machines_n11_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = machines_n11_a_graph_v
}

machines_n11_a_graph_v : Binding {
    expression = "t.graph"
    dependencies = ["t.graph"]
}

machines_n11_a_current : Argument {
    parameter = "current"
    form = Binding
    value = machines_n11_a_current_v
}

machines_n11_a_current_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}

machines_n11_a_enabled : Argument {
    parameter = "enabled"
    form = Binding
    value = machines_n11_a_enabled_v
}

machines_n11_a_enabled_v : Binding {
    expression = "sim.data.enabled"
    dependencies = ["sim.data.enabled"]
}

machines_n11_a_taken : Argument {
    parameter = "taken"
    form = Binding
    value = machines_n11_a_taken_v
}

machines_n11_a_taken_v : Binding {
    expression = "sim.data.taken"
    dependencies = ["sim.data.taken"]
}

machines_n11_a_maybe : Argument {
    parameter = "maybe"
    form = Binding
    value = machines_n11_a_maybe_v
}

machines_n11_a_maybe_v : Binding {
    expression = "sim.data.maybe"
    dependencies = ["sim.data.maybe"]
}

machines_n11_a_failing : Argument {
    parameter = "failing"
    form = Binding
    value = machines_n11_a_failing_v
}

machines_n11_a_failing_v : Binding {
    expression = "sim.data.failing"
    dependencies = ["sim.data.failing"]
}
