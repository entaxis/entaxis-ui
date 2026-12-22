spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Choose, Component, MessageText, Parameter, ProgramScope, Run, SlotFill, TextRuns}

# A run of the echo on a grant that lacks the environment name it requires, whose start the host refuses; its status and the start message show why.
narrow : Component {
    symbol = "Narrow"
    parameters = [narrow_p_title]
    body = narrow_n0
}

narrow_p_title : Parameter {
    name = "title"
    valueType = "Text"
    default = "Narrow"
}

narrow_n0 : Body {
    form = Call
    call = narrow_n0_call
}

narrow_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [narrow_n0_a_id]
    slots = [narrow_n0_children]
}

narrow_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "narrow"
}

narrow_n0_children : SlotFill {
    slot = "children"
    content = [narrow_n1, narrow_n2]
}

narrow_n1 : Body {
    form = Call
    call = narrow_n1_call
}

narrow_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [narrow_n1_a_id]
    slots = [narrow_n1_children]
}

narrow_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

narrow_n1_children : SlotFill {
    slot = "children"
    content = [narrow_n1_text]
}

narrow_n1_text : Body {
    form = TextRuns
    runs = narrow_n1_runs
}

narrow_n1_runs : TextRuns {
    runs = [narrow_n1_r0]
}

narrow_n1_r0 : Run {
    form = Binding
    binding = narrow_n1_r0_v
}

narrow_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

narrow_n2 : Body {
    form = Program
    program = narrow_n2_program
}

narrow_n2_program : ProgramScope {
    run = narrowRun
    as = "run"
    body = narrow_n3
    messages = [narrow_n2_isolationMessage, narrow_n2_startMessage, narrow_n2_loadMessage, narrow_n2_refusedMessage, narrow_n2_trapMessage]
}

narrow_n2_isolationMessage : MessageText {
    code = "isolation"
    text = narrow_n2_isolationMessage_text
}

narrow_n2_isolationMessage_text : TextRuns {
    runs = [narrow_n2_isolationMessage_text_r0]
}

narrow_n2_isolationMessage_text_r0 : Run {
    form = Literal
    literal = "Not cross-origin isolated: {detail}"
}

narrow_n2_startMessage : MessageText {
    code = "start"
    text = narrow_n2_startMessage_text
}

narrow_n2_startMessage_text : TextRuns {
    runs = [narrow_n2_startMessage_text_r0]
}

narrow_n2_startMessage_text_r0 : Run {
    form = Literal
    literal = "Not started: {code}: {detail}"
}

narrow_n2_loadMessage : MessageText {
    code = "load"
    text = narrow_n2_loadMessage_text
}

narrow_n2_loadMessage_text : TextRuns {
    runs = [narrow_n2_loadMessage_text_r0]
}

narrow_n2_loadMessage_text_r0 : Run {
    form = Literal
    literal = "Not loaded: {detail}"
}

narrow_n2_refusedMessage : MessageText {
    code = "refused"
    text = narrow_n2_refusedMessage_text
}

narrow_n2_refusedMessage_text : TextRuns {
    runs = [narrow_n2_refusedMessage_text_r0]
}

narrow_n2_refusedMessage_text_r0 : Run {
    form = Literal
    literal = "Refused {primitive}: {detail}"
}

narrow_n2_trapMessage : MessageText {
    code = "trap"
    text = narrow_n2_trapMessage_text
}

narrow_n2_trapMessage_text : TextRuns {
    runs = [narrow_n2_trapMessage_text_r0]
}

narrow_n2_trapMessage_text_r0 : Run {
    form = Literal
    literal = "Stopped: {detail}"
}

narrow_n3 : Body {
    form = Call
    call = narrow_n3_call
}

narrow_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [narrow_n3_a_id]
    slots = [narrow_n3_children]
}

narrow_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "program"
}

narrow_n3_children : SlotFill {
    slot = "children"
    content = [narrow_n4, narrow_n7, narrow_n9]
}

narrow_n4 : Body {
    form = Call
    call = narrow_n4_call
}

narrow_n4_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [narrow_n4_a_id]
    slots = [narrow_n4_children]
}

narrow_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

narrow_n4_children : SlotFill {
    slot = "children"
    content = [narrow_n5, narrow_n6]
}

narrow_n5 : Body {
    form = Call
    call = narrow_n5_call
}

narrow_n5_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [narrow_n5_a_id, narrow_n5_a_level]
    slots = [narrow_n5_children]
}

narrow_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

narrow_n5_a_level : Argument {
    parameter = "level"
    form = Binding
    value = narrow_n5_a_level_v
}

narrow_n5_a_level_v : Binding {
    expression = "2"
}

narrow_n5_children : SlotFill {
    slot = "children"
    content = [narrow_n5_text]
}

narrow_n5_text : Body {
    form = TextRuns
    runs = narrow_n5_runs
}

narrow_n5_runs : TextRuns {
    runs = [narrow_n5_r0]
}

narrow_n5_r0 : Run {
    form = Literal
    literal = "Narrow"
}

narrow_n6 : Body {
    form = Call
    call = narrow_n6_call
}

narrow_n6_call : Call {
    component = ui::kit::kitRunStatus
    arguments = [narrow_n6_a_id, narrow_n6_a_run]
}

narrow_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

narrow_n6_a_run : Argument {
    parameter = "run"
    form = Binding
    value = narrow_n6_a_run_v
}

narrow_n6_a_run_v : Binding {
    expression = "run"
    dependencies = ["run"]
}

narrow_n7 : Body {
    form = Choose
    choose = narrow_n7_choose
}

narrow_n7_choose : Choose {
    predicate = narrow_n7_test
    thenBody = narrow_n8
}

narrow_n7_test : Binding {
    expression = "run.error != \"\""
    resultType = "Bool"
    dependencies = ["run.error"]
}

narrow_n8 : Body {
    form = Call
    call = narrow_n8_call
}

narrow_n8_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [narrow_n8_a_id]
    slots = [narrow_n8_children]
}

narrow_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

narrow_n8_children : SlotFill {
    slot = "children"
    content = [narrow_n8_text]
}

narrow_n8_text : Body {
    form = TextRuns
    runs = narrow_n8_runs
}

narrow_n8_runs : TextRuns {
    runs = [narrow_n8_r0]
}

narrow_n8_r0 : Run {
    form = Binding
    binding = narrow_n8_r0_v
}

narrow_n8_r0_v : Binding {
    expression = "run.error"
    dependencies = ["run.error"]
}

narrow_n9 : Body {
    form = Call
    call = narrow_n9_call
}

narrow_n9_call : Call {
    component = ui::kit::kitRunLog
    arguments = [narrow_n9_a_id, narrow_n9_a_label, narrow_n9_a_lines, narrow_n9_a_dropped]
}

narrow_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

narrow_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Output"
}

narrow_n9_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = narrow_n9_a_lines_v
}

narrow_n9_a_lines_v : Binding {
    expression = "run.output"
    dependencies = ["run.output"]
}

narrow_n9_a_dropped : Argument {
    parameter = "dropped"
    form = Binding
    value = narrow_n9_a_dropped_v
}

narrow_n9_a_dropped_v : Binding {
    expression = "run.dropped"
    dependencies = ["run.dropped"]
}
