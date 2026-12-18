spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Parameter, ProgramScope, Query, Run, SlotFill, TextRuns}

# Two runs of the echo in one page, each with its status, its Start or Stop and its output, and a read of each, sent to its own run; a form posts to the first, and both reads follow it.
pair : Component {
    symbol = "Pair"
    parameters = [pair_p_title]
    body = pair_n0
}

pair_p_title : Parameter {
    name = "title"
    valueType = "Text"
    default = "Pair"
}

pair_n0 : Body {
    form = Call
    call = pair_n0_call
}

pair_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [pair_n0_a_id]
    slots = [pair_n0_children]
}

pair_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "pair"
}

pair_n0_children : SlotFill {
    slot = "children"
    content = [pair_n1, pair_n2, pair_n8, pair_n18, pair_n23, pair_n28]
}

pair_n1 : Body {
    form = Call
    call = pair_n1_call
}

pair_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [pair_n1_a_id]
    slots = [pair_n1_children]
}

pair_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

pair_n1_children : SlotFill {
    slot = "children"
    content = [pair_n1_text]
}

pair_n1_text : Body {
    form = TextRuns
    runs = pair_n1_runs
}

pair_n1_runs : TextRuns {
    runs = [pair_n1_r0]
}

pair_n1_r0 : Run {
    form = Binding
    binding = pair_n1_r0_v
}

pair_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

pair_n2 : Body {
    form = Program
    program = pair_n2_program
}

pair_n2_program : ProgramScope {
    run = echoRun
    as = "run"
    body = pair_n3
    messages = [pair_n2_isolationMessage, pair_n2_startMessage, pair_n2_loadMessage, pair_n2_refusedMessage, pair_n2_trapMessage]
}

pair_n2_isolationMessage : MessageText {
    code = "isolation"
    text = pair_n2_isolationMessage_text
}

pair_n2_isolationMessage_text : TextRuns {
    runs = [pair_n2_isolationMessage_text_r0]
}

pair_n2_isolationMessage_text_r0 : Run {
    form = Literal
    literal = "Not cross-origin isolated: {detail}"
}

pair_n2_startMessage : MessageText {
    code = "start"
    text = pair_n2_startMessage_text
}

pair_n2_startMessage_text : TextRuns {
    runs = [pair_n2_startMessage_text_r0]
}

pair_n2_startMessage_text_r0 : Run {
    form = Literal
    literal = "Not started: {code}: {detail}"
}

pair_n2_loadMessage : MessageText {
    code = "load"
    text = pair_n2_loadMessage_text
}

pair_n2_loadMessage_text : TextRuns {
    runs = [pair_n2_loadMessage_text_r0]
}

pair_n2_loadMessage_text_r0 : Run {
    form = Literal
    literal = "Not loaded: {detail}"
}

pair_n2_refusedMessage : MessageText {
    code = "refused"
    text = pair_n2_refusedMessage_text
}

pair_n2_refusedMessage_text : TextRuns {
    runs = [pair_n2_refusedMessage_text_r0]
}

pair_n2_refusedMessage_text_r0 : Run {
    form = Literal
    literal = "Refused {primitive}: {detail}"
}

pair_n2_trapMessage : MessageText {
    code = "trap"
    text = pair_n2_trapMessage_text
}

pair_n2_trapMessage_text : TextRuns {
    runs = [pair_n2_trapMessage_text_r0]
}

pair_n2_trapMessage_text_r0 : Run {
    form = Literal
    literal = "Stopped: {detail}"
}

pair_n3 : Body {
    form = Call
    call = pair_n3_call
}

pair_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [pair_n3_a_id]
    slots = [pair_n3_children]
}

pair_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "echo"
}

pair_n3_children : SlotFill {
    slot = "children"
    content = [pair_n4, pair_n7]
}

pair_n4 : Body {
    form = Call
    call = pair_n4_call
}

pair_n4_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [pair_n4_a_id]
    slots = [pair_n4_children]
}

pair_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

pair_n4_children : SlotFill {
    slot = "children"
    content = [pair_n5, pair_n6]
}

pair_n5 : Body {
    form = Call
    call = pair_n5_call
}

pair_n5_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [pair_n5_a_id, pair_n5_a_level]
    slots = [pair_n5_children]
}

pair_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

pair_n5_a_level : Argument {
    parameter = "level"
    form = Binding
    value = pair_n5_a_level_v
}

pair_n5_a_level_v : Binding {
    expression = "2"
}

pair_n5_children : SlotFill {
    slot = "children"
    content = [pair_n5_text]
}

pair_n5_text : Body {
    form = TextRuns
    runs = pair_n5_runs
}

pair_n5_runs : TextRuns {
    runs = [pair_n5_r0]
}

pair_n5_r0 : Run {
    form = Literal
    literal = "Echo"
}

pair_n6 : Body {
    form = Call
    call = pair_n6_call
}

pair_n6_call : Call {
    component = ui::kit::kitRunStatus
    arguments = [pair_n6_a_id, pair_n6_a_run]
}

pair_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

pair_n6_a_run : Argument {
    parameter = "run"
    form = Binding
    value = pair_n6_a_run_v
}

pair_n6_a_run_v : Binding {
    expression = "run"
    dependencies = ["run"]
}

pair_n7 : Body {
    form = Call
    call = pair_n7_call
}

pair_n7_call : Call {
    component = ui::kit::kitRunLog
    arguments = [pair_n7_a_id, pair_n7_a_label, pair_n7_a_lines, pair_n7_a_dropped]
}

pair_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

pair_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Echo output"
}

pair_n7_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = pair_n7_a_lines_v
}

pair_n7_a_lines_v : Binding {
    expression = "run.output"
    dependencies = ["run.output"]
}

pair_n7_a_dropped : Argument {
    parameter = "dropped"
    form = Binding
    value = pair_n7_a_dropped_v
}

pair_n7_a_dropped_v : Binding {
    expression = "run.dropped"
    dependencies = ["run.dropped"]
}

pair_n8 : Body {
    form = Program
    program = pair_n8_program
}

pair_n8_program : ProgramScope {
    run = otherRun
    as = "other"
    body = pair_n9
    messages = [pair_n8_isolationMessage, pair_n8_startMessage, pair_n8_loadMessage, pair_n8_refusedMessage, pair_n8_trapMessage]
}

pair_n8_isolationMessage : MessageText {
    code = "isolation"
    text = pair_n8_isolationMessage_text
}

pair_n8_isolationMessage_text : TextRuns {
    runs = [pair_n8_isolationMessage_text_r0]
}

pair_n8_isolationMessage_text_r0 : Run {
    form = Literal
    literal = "Not cross-origin isolated: {detail}"
}

pair_n8_startMessage : MessageText {
    code = "start"
    text = pair_n8_startMessage_text
}

pair_n8_startMessage_text : TextRuns {
    runs = [pair_n8_startMessage_text_r0]
}

pair_n8_startMessage_text_r0 : Run {
    form = Literal
    literal = "Not started: {code}: {detail}"
}

pair_n8_loadMessage : MessageText {
    code = "load"
    text = pair_n8_loadMessage_text
}

pair_n8_loadMessage_text : TextRuns {
    runs = [pair_n8_loadMessage_text_r0]
}

pair_n8_loadMessage_text_r0 : Run {
    form = Literal
    literal = "Not loaded: {detail}"
}

pair_n8_refusedMessage : MessageText {
    code = "refused"
    text = pair_n8_refusedMessage_text
}

pair_n8_refusedMessage_text : TextRuns {
    runs = [pair_n8_refusedMessage_text_r0]
}

pair_n8_refusedMessage_text_r0 : Run {
    form = Literal
    literal = "Refused {primitive}: {detail}"
}

pair_n8_trapMessage : MessageText {
    code = "trap"
    text = pair_n8_trapMessage_text
}

pair_n8_trapMessage_text : TextRuns {
    runs = [pair_n8_trapMessage_text_r0]
}

pair_n8_trapMessage_text_r0 : Run {
    form = Literal
    literal = "Stopped: {detail}"
}

pair_n9 : Body {
    form = Call
    call = pair_n9_call
}

pair_n9_call : Call {
    component = ui::kit::kitPanel
    arguments = [pair_n9_a_id]
    slots = [pair_n9_children]
}

pair_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "other"
}

pair_n9_children : SlotFill {
    slot = "children"
    content = [pair_n10, pair_n13, pair_n17]
}

pair_n10 : Body {
    form = Call
    call = pair_n10_call
}

pair_n10_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [pair_n10_a_id]
    slots = [pair_n10_children]
}

pair_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

pair_n10_children : SlotFill {
    slot = "children"
    content = [pair_n11, pair_n12]
}

pair_n11 : Body {
    form = Call
    call = pair_n11_call
}

pair_n11_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [pair_n11_a_id, pair_n11_a_level]
    slots = [pair_n11_children]
}

pair_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

pair_n11_a_level : Argument {
    parameter = "level"
    form = Binding
    value = pair_n11_a_level_v
}

pair_n11_a_level_v : Binding {
    expression = "2"
}

pair_n11_children : SlotFill {
    slot = "children"
    content = [pair_n11_text]
}

pair_n11_text : Body {
    form = TextRuns
    runs = pair_n11_runs
}

pair_n11_runs : TextRuns {
    runs = [pair_n11_r0]
}

pair_n11_r0 : Run {
    form = Literal
    literal = "Other"
}

pair_n12 : Body {
    form = Call
    call = pair_n12_call
}

pair_n12_call : Call {
    component = ui::kit::kitRunStatus
    arguments = [pair_n12_a_id, pair_n12_a_run]
}

pair_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

pair_n12_a_run : Argument {
    parameter = "run"
    form = Binding
    value = pair_n12_a_run_v
}

pair_n12_a_run_v : Binding {
    expression = "other"
    dependencies = ["other"]
}

pair_n13 : Body {
    form = Call
    call = pair_n13_call
}

pair_n13_call : Call {
    component = ui::kit::kitActionRow
    arguments = [pair_n13_a_id]
    slots = [pair_n13_children]
}

pair_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "controls"
}

pair_n13_children : SlotFill {
    slot = "children"
    content = [pair_n14]
}

pair_n14 : Body {
    form = Choose
    choose = pair_n14_choose
}

pair_n14_choose : Choose {
    predicate = pair_n14_test
    thenBody = pair_n15
    elseBody = pair_n16
}

pair_n14_test : Binding {
    expression = "other.phase == Running"
    resultType = "Bool"
    dependencies = ["other.phase"]
}

pair_n15 : Body {
    form = Call
    call = pair_n15_call
}

pair_n15_call : Call {
    component = ui::kit::kitActionButton
    arguments = [pair_n15_a_id, pair_n15_a_variant]
    slots = [pair_n15_children]
    events = [pair_n15_press]
}

pair_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stop"
}

pair_n15_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

pair_n15_press : EventBinding {
    event = Press
    action = stopOther
    concurrency = Exclusive
}

pair_n15_children : SlotFill {
    slot = "children"
    content = [pair_n15_text]
}

pair_n15_text : Body {
    form = TextRuns
    runs = pair_n15_runs
}

pair_n15_runs : TextRuns {
    runs = [pair_n15_r0]
}

pair_n15_r0 : Run {
    form = Literal
    literal = "Stop other"
}

pair_n16 : Body {
    form = Call
    call = pair_n16_call
}

pair_n16_call : Call {
    component = ui::kit::kitActionButton
    arguments = [pair_n16_a_id]
    slots = [pair_n16_children]
    events = [pair_n16_press]
}

pair_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "start"
}

pair_n16_press : EventBinding {
    event = Press
    action = startOther
    concurrency = Exclusive
}

pair_n16_children : SlotFill {
    slot = "children"
    content = [pair_n16_text]
}

pair_n16_text : Body {
    form = TextRuns
    runs = pair_n16_runs
}

pair_n16_runs : TextRuns {
    runs = [pair_n16_r0]
}

pair_n16_r0 : Run {
    form = Literal
    literal = "Start other"
}

pair_n17 : Body {
    form = Call
    call = pair_n17_call
}

pair_n17_call : Call {
    component = ui::kit::kitRunLog
    arguments = [pair_n17_a_id, pair_n17_a_label, pair_n17_a_lines, pair_n17_a_dropped]
}

pair_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

pair_n17_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Other output"
}

pair_n17_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = pair_n17_a_lines_v
}

pair_n17_a_lines_v : Binding {
    expression = "other.output"
    dependencies = ["other.output"]
}

pair_n17_a_dropped : Argument {
    parameter = "dropped"
    form = Binding
    value = pair_n17_a_dropped_v
}

pair_n17_a_dropped_v : Binding {
    expression = "other.dropped"
    dependencies = ["other.dropped"]
}

pair_n18 : Body {
    form = Query
    query = pair_n18_query
}

pair_n18_query : Query {
    source = items
    as = "items"
    body = pair_n19
    messages = [pair_n18_httpMessage, pair_n18_httpTextMessage, pair_n18_httpEmptyMessage, pair_n18_networkMessage, pair_n18_answerMessage, pair_n18_inputMessage]
}

pair_n18_httpMessage : MessageText {
    code = "http"
    text = pair_n18_httpMessage_text
}

pair_n18_httpMessage_text : TextRuns {
    runs = [pair_n18_httpMessage_text_r0]
}

pair_n18_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

pair_n18_httpTextMessage : MessageText {
    code = "httpText"
    text = pair_n18_httpTextMessage_text
}

pair_n18_httpTextMessage_text : TextRuns {
    runs = [pair_n18_httpTextMessage_text_r0]
}

pair_n18_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

pair_n18_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = pair_n18_httpEmptyMessage_text
}

pair_n18_httpEmptyMessage_text : TextRuns {
    runs = [pair_n18_httpEmptyMessage_text_r0]
}

pair_n18_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

pair_n18_networkMessage : MessageText {
    code = "network"
    text = pair_n18_networkMessage_text
}

pair_n18_networkMessage_text : TextRuns {
    runs = [pair_n18_networkMessage_text_r0]
}

pair_n18_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

pair_n18_answerMessage : MessageText {
    code = "answer"
    text = pair_n18_answerMessage_text
}

pair_n18_answerMessage_text : TextRuns {
    runs = [pair_n18_answerMessage_text_r0]
}

pair_n18_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

pair_n18_inputMessage : MessageText {
    code = "input"
    text = pair_n18_inputMessage_text
}

pair_n18_inputMessage_text : TextRuns {
    runs = [pair_n18_inputMessage_text_r0]
}

pair_n18_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

pair_n19 : Body {
    form = Call
    call = pair_n19_call
}

pair_n19_call : Call {
    component = ui::kit::kitStack
    arguments = [pair_n19_a_id]
    slots = [pair_n19_children]
}

pair_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-echo"
}

pair_n19_children : SlotFill {
    slot = "children"
    content = [pair_n20, pair_n22]
}

pair_n20 : Body {
    form = Choose
    choose = pair_n20_choose
}

pair_n20_choose : Choose {
    predicate = pair_n20_test
    thenBody = pair_n21
}

pair_n20_test : Binding {
    expression = "items.phase == Failed"
    resultType = "Bool"
    dependencies = ["items.phase"]
}

pair_n21 : Body {
    form = Call
    call = pair_n21_call
}

pair_n21_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [pair_n21_a_id]
    slots = [pair_n21_children]
}

pair_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

pair_n21_children : SlotFill {
    slot = "children"
    content = [pair_n21_text]
}

pair_n21_text : Body {
    form = TextRuns
    runs = pair_n21_runs
}

pair_n21_runs : TextRuns {
    runs = [pair_n21_r0]
}

pair_n21_r0 : Run {
    form = Binding
    binding = pair_n21_r0_v
}

pair_n21_r0_v : Binding {
    expression = "items.error"
    dependencies = ["items.error"]
}

pair_n22 : Body {
    form = Call
    call = pair_n22_call
}

pair_n22_call : Call {
    component = ui::kit::kitParagraph
    arguments = [pair_n22_a_id]
    slots = [pair_n22_children]
}

pair_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "posts"
}

pair_n22_children : SlotFill {
    slot = "children"
    content = [pair_n22_text]
}

pair_n22_text : Body {
    form = TextRuns
    runs = pair_n22_runs
}

pair_n22_runs : TextRuns {
    runs = [pair_n22_r0, pair_n22_r1]
}

pair_n22_r0 : Run {
    form = Literal
    literal = "echo posts "
}

pair_n22_r1 : Run {
    form = Binding
    binding = pair_n22_r1_v
}

pair_n22_r1_v : Binding {
    expression = "items.data.posts"
    dependencies = ["items.data.posts"]
}

pair_n23 : Body {
    form = Query
    query = pair_n23_query
}

pair_n23_query : Query {
    source = otherItems
    as = "otherItems"
    body = pair_n24
    messages = [pair_n23_httpMessage, pair_n23_httpTextMessage, pair_n23_httpEmptyMessage, pair_n23_networkMessage, pair_n23_answerMessage, pair_n23_inputMessage]
}

pair_n23_httpMessage : MessageText {
    code = "http"
    text = pair_n23_httpMessage_text
}

pair_n23_httpMessage_text : TextRuns {
    runs = [pair_n23_httpMessage_text_r0]
}

pair_n23_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

pair_n23_httpTextMessage : MessageText {
    code = "httpText"
    text = pair_n23_httpTextMessage_text
}

pair_n23_httpTextMessage_text : TextRuns {
    runs = [pair_n23_httpTextMessage_text_r0]
}

pair_n23_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

pair_n23_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = pair_n23_httpEmptyMessage_text
}

pair_n23_httpEmptyMessage_text : TextRuns {
    runs = [pair_n23_httpEmptyMessage_text_r0]
}

pair_n23_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

pair_n23_networkMessage : MessageText {
    code = "network"
    text = pair_n23_networkMessage_text
}

pair_n23_networkMessage_text : TextRuns {
    runs = [pair_n23_networkMessage_text_r0]
}

pair_n23_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

pair_n23_answerMessage : MessageText {
    code = "answer"
    text = pair_n23_answerMessage_text
}

pair_n23_answerMessage_text : TextRuns {
    runs = [pair_n23_answerMessage_text_r0]
}

pair_n23_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

pair_n23_inputMessage : MessageText {
    code = "input"
    text = pair_n23_inputMessage_text
}

pair_n23_inputMessage_text : TextRuns {
    runs = [pair_n23_inputMessage_text_r0]
}

pair_n23_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

pair_n24 : Body {
    form = Call
    call = pair_n24_call
}

pair_n24_call : Call {
    component = ui::kit::kitStack
    arguments = [pair_n24_a_id]
    slots = [pair_n24_children]
}

pair_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-other"
}

pair_n24_children : SlotFill {
    slot = "children"
    content = [pair_n25, pair_n27]
}

pair_n25 : Body {
    form = Choose
    choose = pair_n25_choose
}

pair_n25_choose : Choose {
    predicate = pair_n25_test
    thenBody = pair_n26
}

pair_n25_test : Binding {
    expression = "otherItems.phase == Failed"
    resultType = "Bool"
    dependencies = ["otherItems.phase"]
}

pair_n26 : Body {
    form = Call
    call = pair_n26_call
}

pair_n26_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [pair_n26_a_id]
    slots = [pair_n26_children]
}

pair_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "read-error"
}

pair_n26_children : SlotFill {
    slot = "children"
    content = [pair_n26_text]
}

pair_n26_text : Body {
    form = TextRuns
    runs = pair_n26_runs
}

pair_n26_runs : TextRuns {
    runs = [pair_n26_r0]
}

pair_n26_r0 : Run {
    form = Binding
    binding = pair_n26_r0_v
}

pair_n26_r0_v : Binding {
    expression = "otherItems.error"
    dependencies = ["otherItems.error"]
}

pair_n27 : Body {
    form = Call
    call = pair_n27_call
}

pair_n27_call : Call {
    component = ui::kit::kitParagraph
    arguments = [pair_n27_a_id]
    slots = [pair_n27_children]
}

pair_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "posts"
}

pair_n27_children : SlotFill {
    slot = "children"
    content = [pair_n27_text]
}

pair_n27_text : Body {
    form = TextRuns
    runs = pair_n27_runs
}

pair_n27_runs : TextRuns {
    runs = [pair_n27_r0, pair_n27_r1]
}

pair_n27_r0 : Run {
    form = Literal
    literal = "other posts "
}

pair_n27_r1 : Run {
    form = Binding
    binding = pair_n27_r1_v
}

pair_n27_r1_v : Binding {
    expression = "otherItems.data.posts"
    dependencies = ["otherItems.data.posts"]
}

pair_n28 : Body {
    form = Call
    call = pair_n28_call
}

pair_n28_call : Call {
    component = ui::kit::kitForm
    arguments = [pair_n28_a_id, pair_n28_a_label, pair_n28_a_httpMessage, pair_n28_a_httpTextMessage, pair_n28_a_httpEmptyMessage, pair_n28_a_networkMessage, pair_n28_a_answerMessage, pair_n28_a_inputMessage, pair_n28_a_timeoutMessage]
    slots = [pair_n28_children]
    as = "form"
    events = [pair_n28_submit]
}

pair_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "add"
}

pair_n28_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Add"
}

pair_n28_a_httpMessage : Argument {
    parameter = "httpMessage"
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

pair_n28_a_httpTextMessage : Argument {
    parameter = "httpTextMessage"
    form = Literal
    literal = "HTTP {status}: {text}"
}

pair_n28_a_httpEmptyMessage : Argument {
    parameter = "httpEmptyMessage"
    form = Literal
    literal = "HTTP {status}"
}

pair_n28_a_networkMessage : Argument {
    parameter = "networkMessage"
    form = Literal
    literal = "network: {reason}"
}

pair_n28_a_answerMessage : Argument {
    parameter = "answerMessage"
    form = Literal
    literal = "bad answer: {detail}"
}

pair_n28_a_inputMessage : Argument {
    parameter = "inputMessage"
    form = Literal
    literal = "bad input: {detail}"
}

pair_n28_a_timeoutMessage : Argument {
    parameter = "timeoutMessage"
    form = Literal
    literal = "no answer"
}

pair_n28_submit : EventBinding {
    event = Submit
    action = addItem
    arguments = [pair_n28_x_args]
    concurrency = Exclusive
}

pair_n28_x_args : Argument {
    parameter = "args"
    form = Binding
    value = pair_n28_x_args_v
}

pair_n28_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

pair_n28_children : SlotFill {
    slot = "children"
    content = [pair_n29, pair_n30]
}

pair_n29 : Body {
    form = Call
    call = pair_n29_call
}

pair_n29_call : Call {
    component = ui::kit::kitTextField
    arguments = [pair_n29_a_id, pair_n29_a_name, pair_n29_a_label, pair_n29_a_required]
    slots = [pair_n29_children]
}

pair_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

pair_n29_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "text"
}

pair_n29_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Text"
}

pair_n29_a_required : Argument {
    parameter = "required"
    form = Binding
    value = pair_n29_a_required_v
}

pair_n29_a_required_v : Binding {
    expression = "false"
}

pair_n29_children : SlotFill {
    slot = "children"
    content = [pair_n29_text]
}

pair_n29_text : Body {
    form = TextRuns
    runs = pair_n29_runs
}

pair_n29_runs : TextRuns {
    runs = [pair_n29_r0]
}

pair_n29_r0 : Run {
    form = Literal
    literal = "Text"
}

pair_n30 : Body {
    form = Call
    call = pair_n30_call
}

pair_n30_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [pair_n30_a_id]
    slots = [pair_n30_children]
}

pair_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "send"
}

pair_n30_children : SlotFill {
    slot = "children"
    content = [pair_n30_text]
}

pair_n30_text : Body {
    form = TextRuns
    runs = pair_n30_runs
}

pair_n30_runs : TextRuns {
    runs = [pair_n30_r0]
}

pair_n30_r0 : Run {
    form = Literal
    literal = "Send"
}
