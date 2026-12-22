spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Parameter, ProgramScope, Run, SlotFill, TextRuns}

# A cir/1 program run in the page by cir's interpreter - its status, its Stop and its output - and a read and a form whose requests the page sends to it.
mirror : Component {
    symbol = "Mirror"
    parameters = [mirror_p_title]
    body = mirror_n0
}

mirror_p_title : Parameter {
    name = "title"
    valueType = "Text"
    default = "Mirror"
}

mirror_n0 : Body {
    form = Call
    call = mirror_n0_call
}

mirror_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [mirror_n0_a_id]
    slots = [mirror_n0_children]
}

mirror_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "mirror"
}

mirror_n0_children : SlotFill {
    slot = "children"
    content = [mirror_n1, mirror_n2, mirror_n12]
}

mirror_n1 : Body {
    form = Call
    call = mirror_n1_call
}

mirror_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [mirror_n1_a_id]
    slots = [mirror_n1_children]
}

mirror_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

mirror_n1_children : SlotFill {
    slot = "children"
    content = [mirror_n1_text]
}

mirror_n1_text : Body {
    form = TextRuns
    runs = mirror_n1_runs
}

mirror_n1_runs : TextRuns {
    runs = [mirror_n1_r0]
}

mirror_n1_r0 : Run {
    form = Binding
    binding = mirror_n1_r0_v
}

mirror_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

mirror_n2 : Body {
    form = Program
    program = mirror_n2_program
}

mirror_n2_program : ProgramScope {
    run = mirrorRun
    as = "run"
    body = mirror_n3
    messages = [mirror_n2_isolationMessage, mirror_n2_startMessage, mirror_n2_loadMessage, mirror_n2_refusedMessage, mirror_n2_trapMessage]
}

mirror_n2_isolationMessage : MessageText {
    code = "isolation"
    text = mirror_n2_isolationMessage_text
}

mirror_n2_isolationMessage_text : TextRuns {
    runs = [mirror_n2_isolationMessage_text_r0]
}

mirror_n2_isolationMessage_text_r0 : Run {
    form = Literal
    literal = "Not cross-origin isolated: {detail}"
}

mirror_n2_startMessage : MessageText {
    code = "start"
    text = mirror_n2_startMessage_text
}

mirror_n2_startMessage_text : TextRuns {
    runs = [mirror_n2_startMessage_text_r0]
}

mirror_n2_startMessage_text_r0 : Run {
    form = Literal
    literal = "Not started: {code}: {detail}"
}

mirror_n2_loadMessage : MessageText {
    code = "load"
    text = mirror_n2_loadMessage_text
}

mirror_n2_loadMessage_text : TextRuns {
    runs = [mirror_n2_loadMessage_text_r0]
}

mirror_n2_loadMessage_text_r0 : Run {
    form = Literal
    literal = "Not loaded: {detail}"
}

mirror_n2_refusedMessage : MessageText {
    code = "refused"
    text = mirror_n2_refusedMessage_text
}

mirror_n2_refusedMessage_text : TextRuns {
    runs = [mirror_n2_refusedMessage_text_r0]
}

mirror_n2_refusedMessage_text_r0 : Run {
    form = Literal
    literal = "Refused {primitive}: {detail}"
}

mirror_n2_trapMessage : MessageText {
    code = "trap"
    text = mirror_n2_trapMessage_text
}

mirror_n2_trapMessage_text : TextRuns {
    runs = [mirror_n2_trapMessage_text_r0]
}

mirror_n2_trapMessage_text_r0 : Run {
    form = Literal
    literal = "Stopped: {detail}"
}

mirror_n3 : Body {
    form = Call
    call = mirror_n3_call
}

mirror_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [mirror_n3_a_id]
    slots = [mirror_n3_children]
}

mirror_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "program"
}

mirror_n3_children : SlotFill {
    slot = "children"
    content = [mirror_n4, mirror_n7, mirror_n9, mirror_n11]
}

mirror_n4 : Body {
    form = Call
    call = mirror_n4_call
}

mirror_n4_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [mirror_n4_a_id]
    slots = [mirror_n4_children]
}

mirror_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

mirror_n4_children : SlotFill {
    slot = "children"
    content = [mirror_n5, mirror_n6]
}

mirror_n5 : Body {
    form = Call
    call = mirror_n5_call
}

mirror_n5_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [mirror_n5_a_id, mirror_n5_a_level]
    slots = [mirror_n5_children]
}

mirror_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

mirror_n5_a_level : Argument {
    parameter = "level"
    form = Binding
    value = mirror_n5_a_level_v
}

mirror_n5_a_level_v : Binding {
    expression = "2"
}

mirror_n5_children : SlotFill {
    slot = "children"
    content = [mirror_n5_text]
}

mirror_n5_text : Body {
    form = TextRuns
    runs = mirror_n5_runs
}

mirror_n5_runs : TextRuns {
    runs = [mirror_n5_r0]
}

mirror_n5_r0 : Run {
    form = Literal
    literal = "Mirror"
}

mirror_n6 : Body {
    form = Call
    call = mirror_n6_call
}

mirror_n6_call : Call {
    component = ui::kit::kitRunStatus
    arguments = [mirror_n6_a_id, mirror_n6_a_run]
}

mirror_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

mirror_n6_a_run : Argument {
    parameter = "run"
    form = Binding
    value = mirror_n6_a_run_v
}

mirror_n6_a_run_v : Binding {
    expression = "run"
    dependencies = ["run"]
}

mirror_n7 : Body {
    form = Call
    call = mirror_n7_call
}

mirror_n7_call : Call {
    component = ui::kit::kitActionRow
    arguments = [mirror_n7_a_id]
    slots = [mirror_n7_children]
}

mirror_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "controls"
}

mirror_n7_children : SlotFill {
    slot = "children"
    content = [mirror_n8]
}

mirror_n8 : Body {
    form = Call
    call = mirror_n8_call
}

mirror_n8_call : Call {
    component = ui::kit::kitActionButton
    arguments = [mirror_n8_a_id, mirror_n8_a_variant]
    slots = [mirror_n8_children]
    events = [mirror_n8_press]
}

mirror_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stop"
}

mirror_n8_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

mirror_n8_press : EventBinding {
    event = Press
    action = stopMirror
    concurrency = Exclusive
}

mirror_n8_children : SlotFill {
    slot = "children"
    content = [mirror_n8_text]
}

mirror_n8_text : Body {
    form = TextRuns
    runs = mirror_n8_runs
}

mirror_n8_runs : TextRuns {
    runs = [mirror_n8_r0]
}

mirror_n8_r0 : Run {
    form = Literal
    literal = "Stop"
}

mirror_n9 : Body {
    form = Choose
    choose = mirror_n9_choose
}

mirror_n9_choose : Choose {
    predicate = mirror_n9_test
    thenBody = mirror_n10
}

mirror_n9_test : Binding {
    expression = "run.error != \"\""
    resultType = "Bool"
    dependencies = ["run.error"]
}

mirror_n10 : Body {
    form = Call
    call = mirror_n10_call
}

mirror_n10_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [mirror_n10_a_id]
    slots = [mirror_n10_children]
}

mirror_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

mirror_n10_children : SlotFill {
    slot = "children"
    content = [mirror_n10_text]
}

mirror_n10_text : Body {
    form = TextRuns
    runs = mirror_n10_runs
}

mirror_n10_runs : TextRuns {
    runs = [mirror_n10_r0]
}

mirror_n10_r0 : Run {
    form = Binding
    binding = mirror_n10_r0_v
}

mirror_n10_r0_v : Binding {
    expression = "run.error"
    dependencies = ["run.error"]
}

mirror_n11 : Body {
    form = Call
    call = mirror_n11_call
}

mirror_n11_call : Call {
    component = ui::kit::kitRunLog
    arguments = [mirror_n11_a_id, mirror_n11_a_label, mirror_n11_a_lines, mirror_n11_a_dropped]
}

mirror_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

mirror_n11_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Output"
}

mirror_n11_a_lines : Argument {
    parameter = "lines"
    form = Binding
    value = mirror_n11_a_lines_v
}

mirror_n11_a_lines_v : Binding {
    expression = "run.output"
    dependencies = ["run.output"]
}

mirror_n11_a_dropped : Argument {
    parameter = "dropped"
    form = Binding
    value = mirror_n11_a_dropped_v
}

mirror_n11_a_dropped_v : Binding {
    expression = "run.dropped"
    dependencies = ["run.dropped"]
}

mirror_n12 : Body {
    form = Call
    call = mirror_n12_call
}

mirror_n12_call : Call {
    component = actor
    arguments = [mirror_n12_a_id, mirror_n12_a_name]
}

mirror_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "actor"
}

mirror_n12_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "Requests"
}
