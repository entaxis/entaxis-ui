spec 0.1

package livegraph

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, MessageText, Parameter, Query, Run, SlotFill, TextRuns}

# The machine of one type drawn from the graph its simulation answers at run time, from the route _/machine/{type}/live, once in the second panel of segmented tabs and once in a closed disclosure, both hidden when the answer arrives, as entaxis-studio opens on its first tab; the runtime places each graph when it is rendered.
hidden : Component {
    symbol = "Hidden"
    parameters = [hidden_p_title]
    body = hidden_n0
}

hidden_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

hidden_n0 : Body {
    form = Call
    call = hidden_n0_call
}

hidden_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [hidden_n0_a_id]
    slots = [hidden_n0_children]
}

hidden_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "hidden"
}

hidden_n0_children : SlotFill {
    slot = "children"
    content = [hidden_n1, hidden_n2]
}

hidden_n1 : Body {
    form = Call
    call = hidden_n1_call
}

hidden_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [hidden_n1_a_id]
    slots = [hidden_n1_children]
}

hidden_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

hidden_n1_children : SlotFill {
    slot = "children"
    content = [hidden_n1_text]
}

hidden_n1_text : Body {
    form = TextRuns
    runs = hidden_n1_runs
}

hidden_n1_runs : TextRuns {
    runs = [hidden_n1_r0]
}

hidden_n1_r0 : Run {
    form = Binding
    binding = hidden_n1_r0_v
}

hidden_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

hidden_n2 : Body {
    form = Query
    query = hidden_n2_query
}

hidden_n2_query : Query {
    source = liveSim
    arguments = [hidden_n2_a_type]
    as = "sim"
    body = hidden_n3
    messages = [hidden_n2_httpMessage, hidden_n2_httpTextMessage, hidden_n2_httpEmptyMessage, hidden_n2_networkMessage, hidden_n2_answerMessage, hidden_n2_inputMessage]
}

hidden_n2_a_type : Argument {
    parameter = "type"
    form = Literal
    literal = "Article"
}

hidden_n2_httpMessage : MessageText {
    code = "http"
    text = hidden_n2_httpMessage_text
}

hidden_n2_httpMessage_text : TextRuns {
    runs = [hidden_n2_httpMessage_text_r0]
}

hidden_n2_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

hidden_n2_httpTextMessage : MessageText {
    code = "httpText"
    text = hidden_n2_httpTextMessage_text
}

hidden_n2_httpTextMessage_text : TextRuns {
    runs = [hidden_n2_httpTextMessage_text_r0]
}

hidden_n2_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

hidden_n2_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = hidden_n2_httpEmptyMessage_text
}

hidden_n2_httpEmptyMessage_text : TextRuns {
    runs = [hidden_n2_httpEmptyMessage_text_r0]
}

hidden_n2_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

hidden_n2_networkMessage : MessageText {
    code = "network"
    text = hidden_n2_networkMessage_text
}

hidden_n2_networkMessage_text : TextRuns {
    runs = [hidden_n2_networkMessage_text_r0]
}

hidden_n2_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

hidden_n2_answerMessage : MessageText {
    code = "answer"
    text = hidden_n2_answerMessage_text
}

hidden_n2_answerMessage_text : TextRuns {
    runs = [hidden_n2_answerMessage_text_r0]
}

hidden_n2_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

hidden_n2_inputMessage : MessageText {
    code = "input"
    text = hidden_n2_inputMessage_text
}

hidden_n2_inputMessage_text : TextRuns {
    runs = [hidden_n2_inputMessage_text_r0]
}

hidden_n2_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

hidden_n3 : Body {
    form = Call
    call = hidden_n3_call
}

hidden_n3_call : Call {
    component = ui::kit::kitStack
    arguments = [hidden_n3_a_id]
    slots = [hidden_n3_children]
}

hidden_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim"
}

hidden_n3_children : SlotFill {
    slot = "children"
    content = [hidden_n4, hidden_n6, hidden_n22]
}

hidden_n4 : Body {
    form = Choose
    choose = hidden_n4_choose
}

hidden_n4_choose : Choose {
    predicate = hidden_n4_test
    thenBody = hidden_n5
}

hidden_n4_test : Binding {
    expression = "sim.phase == Failed"
    resultType = "Bool"
    dependencies = ["sim.phase"]
}

hidden_n5 : Body {
    form = Call
    call = hidden_n5_call
}

hidden_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [hidden_n5_a_id]
    slots = [hidden_n5_children]
}

hidden_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sim-error"
}

hidden_n5_children : SlotFill {
    slot = "children"
    content = [hidden_n5_text]
}

hidden_n5_text : Body {
    form = TextRuns
    runs = hidden_n5_runs
}

hidden_n5_runs : TextRuns {
    runs = [hidden_n5_r0, hidden_n5_r1]
}

hidden_n5_r0 : Run {
    form = Literal
    literal = "Could not simulate the article: "
}

hidden_n5_r1 : Run {
    form = Binding
    binding = hidden_n5_r1_v
}

hidden_n5_r1_v : Binding {
    expression = "sim.error"
    dependencies = ["sim.error"]
}

hidden_n6 : Body {
    form = Call
    call = hidden_n6_call
}

hidden_n6_call : Call {
    component = ui::kit::kitSegmentedTabs
    arguments = [hidden_n6_a_id, hidden_n6_a_label]
    slots = [hidden_n6_children]
}

hidden_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "views"
}

hidden_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Views"
}

hidden_n6_children : SlotFill {
    slot = "children"
    content = [hidden_n7, hidden_n20]
}

hidden_n7 : Body {
    form = Call
    call = hidden_n7_call
}

hidden_n7_call : Call {
    component = ui::kit::kitTab
    arguments = [hidden_n7_a_id, hidden_n7_a_label]
    slots = [hidden_n7_children]
}

hidden_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

hidden_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "State"
}

hidden_n7_children : SlotFill {
    slot = "children"
    content = [hidden_n8]
}

hidden_n8 : Body {
    form = Call
    call = hidden_n8_call
}

hidden_n8_call : Call {
    component = ui::kit::kitStack
    arguments = [hidden_n8_a_id]
    slots = [hidden_n8_children]
}

hidden_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state-detail"
}

hidden_n8_children : SlotFill {
    slot = "children"
    content = [hidden_n9, hidden_n10]
}

hidden_n9 : Body {
    form = Call
    call = hidden_n9_call
}

hidden_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [hidden_n9_a_id]
    slots = [hidden_n9_children]
}

hidden_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "current"
}

hidden_n9_children : SlotFill {
    slot = "children"
    content = [hidden_n9_text]
}

hidden_n9_text : Body {
    form = TextRuns
    runs = hidden_n9_runs
}

hidden_n9_runs : TextRuns {
    runs = [hidden_n9_r0, hidden_n9_r1, hidden_n9_r2]
}

hidden_n9_r0 : Run {
    form = Literal
    literal = "The article is in "
}

hidden_n9_r1 : Run {
    form = Binding
    binding = hidden_n9_r1_v
}

hidden_n9_r1_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}

hidden_n9_r2 : Run {
    form = Literal
    literal = "."
}

hidden_n10 : Body {
    form = Call
    call = hidden_n10_call
}

hidden_n10_call : Call {
    component = ui::kit::kitDataTable
    arguments = [hidden_n10_a_id]
    slots = [hidden_n10_children]
}

hidden_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "history"
}

hidden_n10_children : SlotFill {
    slot = "children"
    content = [hidden_n11, hidden_n12, hidden_n16]
}

hidden_n11 : Body {
    form = Call
    call = hidden_n11_call
}

hidden_n11_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [hidden_n11_a_id]
    slots = [hidden_n11_children]
}

hidden_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

hidden_n11_children : SlotFill {
    slot = "children"
    content = [hidden_n11_text]
}

hidden_n11_text : Body {
    form = TextRuns
    runs = hidden_n11_runs
}

hidden_n11_runs : TextRuns {
    runs = [hidden_n11_r0]
}

hidden_n11_r0 : Run {
    form = Literal
    literal = "Review history"
}

hidden_n12 : Body {
    form = Element
    element = hidden_n12_el
}

hidden_n12_el : Element {
    id = "head"
    kind = TableRow
    children = [hidden_n13, hidden_n14, hidden_n15]
}

hidden_n13 : Body {
    form = Call
    call = hidden_n13_call
}

hidden_n13_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [hidden_n13_a_id]
    slots = [hidden_n13_children]
}

hidden_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "revision"
}

hidden_n13_children : SlotFill {
    slot = "children"
    content = [hidden_n13_text]
}

hidden_n13_text : Body {
    form = TextRuns
    runs = hidden_n13_runs
}

hidden_n13_runs : TextRuns {
    runs = [hidden_n13_r0]
}

hidden_n13_r0 : Run {
    form = Literal
    literal = "Revision"
}

hidden_n14 : Body {
    form = Call
    call = hidden_n14_call
}

hidden_n14_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [hidden_n14_a_id]
    slots = [hidden_n14_children]
}

hidden_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "review"
}

hidden_n14_children : SlotFill {
    slot = "children"
    content = [hidden_n14_text]
}

hidden_n14_text : Body {
    form = TextRuns
    runs = hidden_n14_runs
}

hidden_n14_runs : TextRuns {
    runs = [hidden_n14_r0]
}

hidden_n14_r0 : Run {
    form = Literal
    literal = "Review"
}

hidden_n15 : Body {
    form = Call
    call = hidden_n15_call
}

hidden_n15_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [hidden_n15_a_id]
    slots = [hidden_n15_children]
}

hidden_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

hidden_n15_children : SlotFill {
    slot = "children"
    content = [hidden_n15_text]
}

hidden_n15_text : Body {
    form = TextRuns
    runs = hidden_n15_runs
}

hidden_n15_runs : TextRuns {
    runs = [hidden_n15_r0]
}

hidden_n15_r0 : Run {
    form = Literal
    literal = "State"
}

hidden_n16 : Body {
    form = Element
    element = hidden_n16_el
}

hidden_n16_el : Element {
    id = "first"
    kind = TableRow
    children = [hidden_n17, hidden_n18, hidden_n19]
}

hidden_n17 : Body {
    form = Call
    call = hidden_n17_call
}

hidden_n17_call : Call {
    component = ui::kit::kitTableCell
    arguments = [hidden_n17_a_id]
    slots = [hidden_n17_children]
}

hidden_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "revision"
}

hidden_n17_children : SlotFill {
    slot = "children"
    content = [hidden_n17_text]
}

hidden_n17_text : Body {
    form = TextRuns
    runs = hidden_n17_runs
}

hidden_n17_runs : TextRuns {
    runs = [hidden_n17_r0]
}

hidden_n17_r0 : Run {
    form = Literal
    literal = "article-revision-de9e77097c14da5690dd2a97e8fa"
}

hidden_n18 : Body {
    form = Call
    call = hidden_n18_call
}

hidden_n18_call : Call {
    component = ui::kit::kitTableCell
    arguments = [hidden_n18_a_id]
    slots = [hidden_n18_children]
}

hidden_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "review"
}

hidden_n18_children : SlotFill {
    slot = "children"
    content = [hidden_n18_text]
}

hidden_n18_text : Body {
    form = TextRuns
    runs = hidden_n18_runs
}

hidden_n18_runs : TextRuns {
    runs = [hidden_n18_r0]
}

hidden_n18_r0 : Run {
    form = Literal
    literal = "First reading"
}

hidden_n19 : Body {
    form = Call
    call = hidden_n19_call
}

hidden_n19_call : Call {
    component = ui::kit::kitTableCell
    arguments = [hidden_n19_a_id]
    slots = [hidden_n19_children]
}

hidden_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

hidden_n19_children : SlotFill {
    slot = "children"
    content = [hidden_n19_text]
}

hidden_n19_text : Body {
    form = TextRuns
    runs = hidden_n19_runs
}

hidden_n19_runs : TextRuns {
    runs = [hidden_n19_r0]
}

hidden_n19_r0 : Run {
    form = Binding
    binding = hidden_n19_r0_v
}

hidden_n19_r0_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}

hidden_n20 : Body {
    form = Call
    call = hidden_n20_call
}

hidden_n20_call : Call {
    component = ui::kit::kitTab
    arguments = [hidden_n20_a_id, hidden_n20_a_label]
    slots = [hidden_n20_children]
}

hidden_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "machine"
}

hidden_n20_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Machine"
}

hidden_n20_children : SlotFill {
    slot = "children"
    content = [hidden_n21]
}

hidden_n21 : Body {
    form = Call
    call = hidden_n21_call
}

hidden_n21_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [hidden_n21_a_id, hidden_n21_a_label, hidden_n21_a_graph, hidden_n21_a_current]
}

hidden_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "tab-graph"
}

hidden_n21_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Article in a tab"
}

hidden_n21_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = hidden_n21_a_graph_v
}

hidden_n21_a_graph_v : Binding {
    expression = "sim.data.graph"
    dependencies = ["sim.data.graph"]
}

hidden_n21_a_current : Argument {
    parameter = "current"
    form = Binding
    value = hidden_n21_a_current_v
}

hidden_n21_a_current_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}

hidden_n22 : Body {
    form = Call
    call = hidden_n22_call
}

hidden_n22_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [hidden_n22_a_id, hidden_n22_a_label]
    slots = [hidden_n22_children]
}

hidden_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "more"
}

hidden_n22_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Machine"
}

hidden_n22_children : SlotFill {
    slot = "children"
    content = [hidden_n23]
}

hidden_n23 : Body {
    form = Call
    call = hidden_n23_call
}

hidden_n23_call : Call {
    component = ui::kit::kitMachineGraph
    arguments = [hidden_n23_a_id, hidden_n23_a_label, hidden_n23_a_graph, hidden_n23_a_current]
}

hidden_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "disclosure-graph"
}

hidden_n23_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Article in a disclosure"
}

hidden_n23_a_graph : Argument {
    parameter = "graph"
    form = Binding
    value = hidden_n23_a_graph_v
}

hidden_n23_a_graph_v : Binding {
    expression = "sim.data.graph"
    dependencies = ["sim.data.graph"]
}

hidden_n23_a_current : Argument {
    parameter = "current"
    form = Binding
    value = hidden_n23_a_current_v
}

hidden_n23_a_current_v : Binding {
    expression = "sim.data.state"
    dependencies = ["sim.data.state"]
}
