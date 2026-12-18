spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Parameter, ProgramScope, Query, Run, SlotFill, TextRuns}

# A program run in the page, the synthetic echo of the run-host fixtures - its status, its Start or Stop and its output - and a read and a form whose requests the page sends to the program's listener in place of its own origin.
echo : Component {
    symbol = "Echo"
    parameters = [echo_p_title]
    body = echo_n0
}

echo_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

echo_n0 : Body {
    form = Call
    call = echo_n0_call
}

echo_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [echo_n0_a_id]
    slots = [echo_n0_children]
}

echo_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "echo"
}

echo_n0_children : SlotFill {
    slot = "children"
    content = [echo_n1, echo_n2, echo_n14, echo_n20]
}

echo_n1 : Body {
    form = Call
    call = echo_n1_call
}

echo_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [echo_n1_a_id]
    slots = [echo_n1_children]
}

echo_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

echo_n1_children : SlotFill {
    slot = "children"
    content = [echo_n1_text]
}

echo_n1_text : Body {
    form = TextRuns
    runs = echo_n1_runs
}

echo_n1_runs : TextRuns {
    runs = [echo_n1_r0]
}

echo_n1_r0 : Run {
    form = Binding
    binding = echo_n1_r0_v
}

echo_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

echo_n2 : Body {
    form = Program
    program = echo_n2_program
}

echo_n2_program : ProgramScope {
    run = echoRun
    as = "run"
    body = echo_n3
    messages = [echo_n2_isolationMessage, echo_n2_startMessage, echo_n2_loadMessage, echo_n2_refusedMessage, echo_n2_trapMessage]
}

echo_n2_isolationMessage : MessageText {
    code = "isolation"
    text = echo_n2_isolationMessage_text
}

echo_n2_isolationMessage_text : TextRuns {
    runs = [echo_n2_isolationMessage_text_r0]
}

echo_n2_isolationMessage_text_r0 : Run {
    form = Literal
    literal = "Not cross-origin isolated: {detail}"
}

echo_n2_startMessage : MessageText {
    code = "start"
    text = echo_n2_startMessage_text
}

echo_n2_startMessage_text : TextRuns {
    runs = [echo_n2_startMessage_text_r0]
}

echo_n2_startMessage_text_r0 : Run {
    form = Literal
    literal = "Not started: {code}: {detail}"
}

echo_n2_loadMessage : MessageText {
    code = "load"
    text = echo_n2_loadMessage_text
}

echo_n2_loadMessage_text : TextRuns {
    runs = [echo_n2_loadMessage_text_r0]
}

echo_n2_loadMessage_text_r0 : Run {
    form = Literal
    literal = "Not loaded: {detail}"
}

echo_n2_refusedMessage : MessageText {
    code = "refused"
    text = echo_n2_refusedMessage_text
}

echo_n2_refusedMessage_text : TextRuns {
    runs = [echo_n2_refusedMessage_text_r0]
}

echo_n2_refusedMessage_text_r0 : Run {
    form = Literal
    literal = "Refused {primitive}: {detail}"
}

echo_n2_trapMessage : MessageText {
    code = "trap"
    text = echo_n2_trapMessage_text
}

echo_n2_trapMessage_text : TextRuns {
    runs = [echo_n2_trapMessage_text_r0]
}

echo_n2_trapMessage_text_r0 : Run {
    form = Literal
    literal = "Stopped: {detail}"
}

echo_n3 : Body {
    form = Call
    call = echo_n3_call
}

echo_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [echo_n3_a_id]
    slots = [echo_n3_children]
}

echo_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "program"
}

echo_n3_children : SlotFill {
    slot = "children"
    content = [echo_n4, echo_n7, echo_n11, echo_n13]
}

echo_n4 : Body {
    form = Call
    call = echo_n4_call
}

echo_n4_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [echo_n4_a_id]
    slots = [echo_n4_children]
}

echo_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

echo_n4_children : SlotFill {
    slot = "children"
    content = [echo_n5, echo_n6]
}

echo_n5 : Body {
    form = Call
    call = echo_n5_call
}

echo_n5_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [echo_n5_a_id, echo_n5_a_level]
    slots = [echo_n5_children]
}

echo_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

echo_n5_a_level : Argument {
    parameter = "level"
    form = Binding
    value = echo_n5_a_level_v
}

echo_n5_a_level_v : Binding {
    expression = "2"
}

echo_n5_children : SlotFill {
    slot = "children"
    content = [echo_n5_text]
}

echo_n5_text : Body {
    form = TextRuns
    runs = echo_n5_runs
}

echo_n5_runs : TextRuns {
    runs = [echo_n5_r0]
}

echo_n5_r0 : Run {
    form = Literal
    literal = "Echo"
}

echo_n6 : Body {
    form = Call
    call = echo_n6_call
}

echo_n6_call : Call {
    component = ui::kit::kitRunStatus
    arguments = [echo_n6_a_id, echo_n6_a_run]
}

echo_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

echo_n6_a_run : Argument {
    parameter = "run"
    form = Binding
    value = echo_n6_a_run_v
}

echo_n6_a_run_v : Binding {
    expression = "run"
    dependencies = ["run"]
}

echo_n7 : Body {
    form = Call
    call = echo_n7_call
}

echo_n7_call : Call {
    component = ui::kit::kitActionRow
    arguments = [echo_n7_a_id]
    slots = [echo_n7_children]
}

echo_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "controls"
}

echo_n7_children : SlotFill {
    slot = "children"
    content = [echo_n8]
}

echo_n8 : Body {
    form = Choose
    choose = echo_n8_choose
}

echo_n8_choose : Choose {
    predicate = echo_n8_test
    thenBody = echo_n9
    elseBody = echo_n10
}

echo_n8_test : Binding {
    expression = "run.phase == Running"
    resultType = "Bool"
    dependencies = ["run.phase"]
}

echo_n9 : Body {
    form = Call
    call = echo_n9_call
}

echo_n9_call : Call {
    component = ui::kit::kitActionButton
    arguments = [echo_n9_a_id, echo_n9_a_variant]
    slots = [echo_n9_children]
    events = [echo_n9_press]
}

echo_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stop"
}

echo_n9_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

echo_n9_press : EventBinding {
    event = Press
    action = stopEcho
    concurrency = Exclusive
}

echo_n9_children : SlotFill {
    slot = "children"
    content = [echo_n9_text]
}

echo_n9_text : Body {
    form = TextRuns
    runs = echo_n9_runs
}

echo_n9_runs : TextRuns {
    runs = [echo_n9_r0]
}

echo_n9_r0 : Run {
    form = Literal
    literal = "Stop"
}

echo_n10 : Body {
    form = Call
    call = echo_n10_call
}

echo_n10_call : Call {
    component = ui::kit::kitActionButton
    arguments = [echo_n10_a_id]
    slots = [echo_n10_children]
    events = [echo_n10_press]
}

echo_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "start"
}

echo_n10_press : EventBinding {
    event = Press
    action = startEcho
    concurrency = Exclusive
}

echo_n10_children : SlotFill {
    slot = "children"
    content = [echo_n10_text]
}

echo_n10_text : Body {
    form = TextRuns
    runs = echo_n10_runs
}

echo_n10_runs : TextRuns {
    runs = [echo_n10_r0]
}

echo_n10_r0 : Run {
    form = Literal
    literal = "Start"
}

echo_n11 : Body {
    form = Choose
    choose = echo_n11_choose
}

echo_n11_choose : Choose {
    predicate = echo_n11_test
    thenBody = echo_n12
}

echo_n11_test : Binding {
    expression = "run.error != \"\""
    resultType = "Bool"
    dependencies = ["run.error"]
}

echo_n12 : Body {
    form = Call
    call = echo_n12_call
}

echo_n12_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [echo_n12_a_id]
    slots = [echo_n12_children]
}

echo_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

echo_n12_children : SlotFill {
    slot = "children"
    content = [echo_n12_text]
}

echo_n12_text : Body {
    form = TextRuns
    runs = echo_n12_runs
}

echo_n12_runs : TextRuns {
    runs = [echo_n12_r0]
}

echo_n12_r0 : Run {
    form = Binding
    binding = echo_n12_r0_v
}

echo_n12_r0_v : Binding {
    expression = "run.error"
    dependencies = ["run.error"]
}

echo_n13 : Body {
    form = Call
    call = echo_n13_call
}

echo_n13_call : Call {
    component = ui::kit::kitRunLog
    arguments = [echo_n13_a_id, echo_n13_a_label, echo_n13_a_lines, echo_n13_a_dropped]
}

echo_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

echo_n13_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Output"
}

echo_n13_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = echo_n13_a_lines_v
}

echo_n13_a_lines_v : Binding {
    expression = "run.output"
    dependencies = ["run.output"]
}

echo_n13_a_dropped : Argument {
    parameter = "dropped"
    form = Binding
    value = echo_n13_a_dropped_v
}

echo_n13_a_dropped_v : Binding {
    expression = "run.dropped"
    dependencies = ["run.dropped"]
}

echo_n14 : Body {
    form = Query
    query = echo_n14_query
}

echo_n14_query : Query {
    source = items
    as = "items"
    body = echo_n15
    messages = [echo_n14_httpMessage, echo_n14_httpTextMessage, echo_n14_httpEmptyMessage, echo_n14_networkMessage, echo_n14_answerMessage, echo_n14_inputMessage]
}

echo_n14_httpMessage : MessageText {
    code = "http"
    text = echo_n14_httpMessage_text
}

echo_n14_httpMessage_text : TextRuns {
    runs = [echo_n14_httpMessage_text_r0]
}

echo_n14_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

echo_n14_httpTextMessage : MessageText {
    code = "httpText"
    text = echo_n14_httpTextMessage_text
}

echo_n14_httpTextMessage_text : TextRuns {
    runs = [echo_n14_httpTextMessage_text_r0]
}

echo_n14_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

echo_n14_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = echo_n14_httpEmptyMessage_text
}

echo_n14_httpEmptyMessage_text : TextRuns {
    runs = [echo_n14_httpEmptyMessage_text_r0]
}

echo_n14_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

echo_n14_networkMessage : MessageText {
    code = "network"
    text = echo_n14_networkMessage_text
}

echo_n14_networkMessage_text : TextRuns {
    runs = [echo_n14_networkMessage_text_r0]
}

echo_n14_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

echo_n14_answerMessage : MessageText {
    code = "answer"
    text = echo_n14_answerMessage_text
}

echo_n14_answerMessage_text : TextRuns {
    runs = [echo_n14_answerMessage_text_r0]
}

echo_n14_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

echo_n14_inputMessage : MessageText {
    code = "input"
    text = echo_n14_inputMessage_text
}

echo_n14_inputMessage_text : TextRuns {
    runs = [echo_n14_inputMessage_text_r0]
}

echo_n14_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

echo_n15 : Body {
    form = Call
    call = echo_n15_call
}

echo_n15_call : Call {
    component = ui::kit::kitStack
    arguments = [echo_n15_a_id]
    slots = [echo_n15_children]
}

echo_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read"
}

echo_n15_children : SlotFill {
    slot = "children"
    content = [echo_n16, echo_n17, echo_n19]
}

echo_n16 : Body {
    form = Call
    call = echo_n16_call
}

echo_n16_call : Call {
    component = ui::kit::kitStatus
    arguments = [echo_n16_a_id]
    slots = [echo_n16_children]
}

echo_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "phase"
}

echo_n16_children : SlotFill {
    slot = "children"
    content = [echo_n16_text]
}

echo_n16_text : Body {
    form = TextRuns
    runs = echo_n16_runs
}

echo_n16_runs : TextRuns {
    runs = [echo_n16_r0]
}

echo_n16_r0 : Run {
    form = Binding
    binding = echo_n16_r0_v
}

echo_n16_r0_v : Binding {
    expression = "items.phase"
    dependencies = ["items.phase"]
}

echo_n17 : Body {
    form = Choose
    choose = echo_n17_choose
}

echo_n17_choose : Choose {
    predicate = echo_n17_test
    thenBody = echo_n18
}

echo_n17_test : Binding {
    expression = "items.phase == Failed"
    resultType = "Bool"
    dependencies = ["items.phase"]
}

echo_n18 : Body {
    form = Call
    call = echo_n18_call
}

echo_n18_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [echo_n18_a_id]
    slots = [echo_n18_children]
}

echo_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

echo_n18_children : SlotFill {
    slot = "children"
    content = [echo_n18_text]
}

echo_n18_text : Body {
    form = TextRuns
    runs = echo_n18_runs
}

echo_n18_runs : TextRuns {
    runs = [echo_n18_r0]
}

echo_n18_r0 : Run {
    form = Binding
    binding = echo_n18_r0_v
}

echo_n18_r0_v : Binding {
    expression = "items.error"
    dependencies = ["items.error"]
}

echo_n19 : Body {
    form = Call
    call = echo_n19_call
}

echo_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [echo_n19_a_id]
    slots = [echo_n19_children]
}

echo_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

echo_n19_children : SlotFill {
    slot = "children"
    content = [echo_n19_text]
}

echo_n19_text : Body {
    form = TextRuns
    runs = echo_n19_runs
}

echo_n19_runs : TextRuns {
    runs = [echo_n19_r0]
}

echo_n19_r0 : Run {
    form = Binding
    binding = echo_n19_r0_v
}

echo_n19_r0_v : Binding {
    expression = "items.data.target"
    dependencies = ["items.data.target"]
}

echo_n20 : Body {
    form = Call
    call = echo_n20_call
}

echo_n20_call : Call {
    component = ui::kit::kitForm
    arguments = [echo_n20_a_id, echo_n20_a_label, echo_n20_a_httpMessage, echo_n20_a_httpTextMessage, echo_n20_a_httpEmptyMessage, echo_n20_a_networkMessage, echo_n20_a_answerMessage, echo_n20_a_inputMessage, echo_n20_a_timeoutMessage]
    slots = [echo_n20_children]
    as = "form"
    events = [echo_n20_submit]
}

echo_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "add"
}

echo_n20_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Add"
}

echo_n20_a_httpMessage : Argument {
    parameter = "httpMessage"
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

echo_n20_a_httpTextMessage : Argument {
    parameter = "httpTextMessage"
    form = Literal
    literal = "HTTP {status}: {text}"
}

echo_n20_a_httpEmptyMessage : Argument {
    parameter = "httpEmptyMessage"
    form = Literal
    literal = "HTTP {status}"
}

echo_n20_a_networkMessage : Argument {
    parameter = "networkMessage"
    form = Literal
    literal = "network: {reason}"
}

echo_n20_a_answerMessage : Argument {
    parameter = "answerMessage"
    form = Literal
    literal = "bad answer: {detail}"
}

echo_n20_a_inputMessage : Argument {
    parameter = "inputMessage"
    form = Literal
    literal = "bad input: {detail}"
}

echo_n20_a_timeoutMessage : Argument {
    parameter = "timeoutMessage"
    form = Literal
    literal = "no answer"
}

echo_n20_submit : EventBinding {
    event = Submit
    action = addItem
    arguments = [echo_n20_x_args]
    concurrency = Exclusive
}

echo_n20_x_args : Argument {
    parameter = "args"
    form = Binding
    value = echo_n20_x_args_v
}

echo_n20_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

echo_n20_children : SlotFill {
    slot = "children"
    content = [echo_n21, echo_n22, echo_n23, echo_n25]
}

echo_n21 : Body {
    form = Call
    call = echo_n21_call
}

echo_n21_call : Call {
    component = ui::kit::kitTextField
    arguments = [echo_n21_a_id, echo_n21_a_name, echo_n21_a_label, echo_n21_a_required]
    slots = [echo_n21_children]
}

echo_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

echo_n21_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "text"
}

echo_n21_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Text"
}

echo_n21_a_required : Argument {
    parameter = "required"
    form = Binding
    value = echo_n21_a_required_v
}

echo_n21_a_required_v : Binding {
    expression = "false"
}

echo_n21_children : SlotFill {
    slot = "children"
    content = [echo_n21_text]
}

echo_n21_text : Body {
    form = TextRuns
    runs = echo_n21_runs
}

echo_n21_runs : TextRuns {
    runs = [echo_n21_r0]
}

echo_n21_r0 : Run {
    form = Literal
    literal = "Text"
}

echo_n22 : Body {
    form = Call
    call = echo_n22_call
}

echo_n22_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [echo_n22_a_id]
    slots = [echo_n22_children]
}

echo_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "send"
}

echo_n22_children : SlotFill {
    slot = "children"
    content = [echo_n22_text]
}

echo_n22_text : Body {
    form = TextRuns
    runs = echo_n22_runs
}

echo_n22_runs : TextRuns {
    runs = [echo_n22_r0]
}

echo_n22_r0 : Run {
    form = Literal
    literal = "Send"
}

echo_n23 : Body {
    form = Choose
    choose = echo_n23_choose
}

echo_n23_choose : Choose {
    predicate = echo_n23_test
    thenBody = echo_n24
}

echo_n23_test : Binding {
    expression = "form.phase == Answered"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

echo_n24 : Body {
    form = Call
    call = echo_n24_call
}

echo_n24_call : Call {
    component = ui::kit::kitParagraph
    arguments = [echo_n24_a_id]
    slots = [echo_n24_children]
}

echo_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

echo_n24_children : SlotFill {
    slot = "children"
    content = [echo_n24_text]
}

echo_n24_text : Body {
    form = TextRuns
    runs = echo_n24_runs
}

echo_n24_runs : TextRuns {
    runs = [echo_n24_r0]
}

echo_n24_r0 : Run {
    form = Binding
    binding = echo_n24_r0_v
}

echo_n24_r0_v : Binding {
    expression = "form.answer.target"
    dependencies = ["form.answer.target"]
}

echo_n25 : Body {
    form = Choose
    choose = echo_n25_choose
}

echo_n25_choose : Choose {
    predicate = echo_n25_test
    thenBody = echo_n26
}

echo_n25_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

echo_n26 : Body {
    form = Call
    call = echo_n26_call
}

echo_n26_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [echo_n26_a_id]
    slots = [echo_n26_children]
}

echo_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "send-error"
}

echo_n26_children : SlotFill {
    slot = "children"
    content = [echo_n26_text]
}

echo_n26_text : Body {
    form = TextRuns
    runs = echo_n26_runs
}

echo_n26_runs : TextRuns {
    runs = [echo_n26_r0]
}

echo_n26_r0 : Run {
    form = Binding
    binding = echo_n26_r0_v
}

echo_n26_r0_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}
