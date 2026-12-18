spec 0.1

package workbench

use ui::{Argument, Binding, Body, Call, Component, EventBinding, Parameter, Query, Run, SlotFill, TextRuns}

# A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, and the number of its scenarios, with Undo and Redo as secondary buttons of forms that reload them.
workbench : Component {
    symbol = "Workbench"
    parameters = [workbench_p_service]
    body = workbench_n0
}

workbench_p_service : Parameter {
    name = "service"
    valueType = "ui::Service"
}

workbench_n0 : Body {
    form = Call
    call = workbench_n0_call
}

workbench_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [workbench_n0_a_id]
    slots = [workbench_n0_children]
}

workbench_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "workbench"
}

workbench_n0_children : SlotFill {
    slot = "children"
    content = [workbench_n1, workbench_n2, workbench_n9, workbench_n14]
}

workbench_n1 : Body {
    form = Call
    call = workbench_n1_call
}

workbench_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [workbench_n1_a_id]
    slots = [workbench_n1_children]
}

workbench_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

workbench_n1_children : SlotFill {
    slot = "children"
    content = [workbench_n1_text]
}

workbench_n1_text : Body {
    form = TextRuns
    runs = workbench_n1_runs
}

workbench_n1_runs : TextRuns {
    runs = [workbench_n1_r0]
}

workbench_n1_r0 : Run {
    form = Literal
    literal = "Workbench"
}

workbench_n2 : Body {
    form = Call
    call = workbench_n2_call
}

workbench_n2_call : Call {
    component = ui::kit::kitToolbar
    arguments = [workbench_n2_a_id]
    slots = [workbench_n2_children]
}

workbench_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "model"
}

workbench_n2_children : SlotFill {
    slot = "children"
    content = [workbench_n3, workbench_n4]
}

workbench_n3 : Body {
    form = Call
    call = workbench_n3_call
}

workbench_n3_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n3_a_id, workbench_n3_a_tone, workbench_n3_a_tones]
    slots = [workbench_n3_children]
}

workbench_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "types"
}

workbench_n3_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n3_a_tone_v
}

workbench_n3_a_tone_v : Binding {
    expression = "count(service.types) > 0"
    dependencies = ["service.types"]
}

workbench_n3_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=info, false=warn, *=neutral"
}

workbench_n3_children : SlotFill {
    slot = "children"
    content = [workbench_n3_text]
}

workbench_n3_text : Body {
    form = TextRuns
    runs = workbench_n3_runs
}

workbench_n3_runs : TextRuns {
    runs = [workbench_n3_r0, workbench_n3_r1]
}

workbench_n3_r0 : Run {
    form = Binding
    binding = workbench_n3_r0_v
}

workbench_n3_r0_v : Binding {
    expression = "count(service.types)"
    dependencies = ["service.types"]
}

workbench_n3_r1 : Run {
    form = Literal
    literal = " types"
}

workbench_n4 : Body {
    form = Call
    call = workbench_n4_call
}

workbench_n4_call : Call {
    component = ui::kit::kitActionRow
    arguments = [workbench_n4_a_id]
    slots = [workbench_n4_children]
}

workbench_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "history"
}

workbench_n4_children : SlotFill {
    slot = "children"
    content = [workbench_n5, workbench_n7]
}

workbench_n5 : Body {
    form = Call
    call = workbench_n5_call
}

workbench_n5_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n5_a_id, workbench_n5_a_label]
    slots = [workbench_n5_children]
    as = "undo"
    events = [workbench_n5_submit]
}

workbench_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "undo"
}

workbench_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Undo"
}

workbench_n5_submit : EventBinding {
    event = Submit
    action = workbenchUndo
    concurrency = Exclusive
}

workbench_n5_children : SlotFill {
    slot = "children"
    content = [workbench_n6]
}

workbench_n6 : Body {
    form = Call
    call = workbench_n6_call
}

workbench_n6_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n6_a_id, workbench_n6_a_variant]
    slots = [workbench_n6_children]
}

workbench_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n6_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

workbench_n6_children : SlotFill {
    slot = "children"
    content = [workbench_n6_text]
}

workbench_n6_text : Body {
    form = TextRuns
    runs = workbench_n6_runs
}

workbench_n6_runs : TextRuns {
    runs = [workbench_n6_r0]
}

workbench_n6_r0 : Run {
    form = Literal
    literal = "Undo"
}

workbench_n7 : Body {
    form = Call
    call = workbench_n7_call
}

workbench_n7_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n7_a_id, workbench_n7_a_label]
    slots = [workbench_n7_children]
    as = "redo"
    events = [workbench_n7_submit]
}

workbench_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "redo"
}

workbench_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Redo"
}

workbench_n7_submit : EventBinding {
    event = Submit
    action = workbenchRedo
    concurrency = Exclusive
}

workbench_n7_children : SlotFill {
    slot = "children"
    content = [workbench_n8]
}

workbench_n8 : Body {
    form = Call
    call = workbench_n8_call
}

workbench_n8_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n8_a_id, workbench_n8_a_variant]
    slots = [workbench_n8_children]
}

workbench_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n8_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

workbench_n8_children : SlotFill {
    slot = "children"
    content = [workbench_n8_text]
}

workbench_n8_text : Body {
    form = TextRuns
    runs = workbench_n8_runs
}

workbench_n8_runs : TextRuns {
    runs = [workbench_n8_r0]
}

workbench_n8_r0 : Run {
    form = Literal
    literal = "Redo"
}

workbench_n9 : Body {
    form = Query
    query = workbench_n9_query
}

workbench_n9_query : Query {
    source = workbenchDiagnostics
    as = "report"
    body = workbench_n10
}

workbench_n10 : Body {
    form = Call
    call = workbench_n10_call
}

workbench_n10_call : Call {
    component = ui::kit::kitChipRow
    arguments = [workbench_n10_a_id, workbench_n10_a_label]
    slots = [workbench_n10_children]
}

workbench_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "summary"
}

workbench_n10_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Diagnostics"
}

workbench_n10_children : SlotFill {
    slot = "children"
    content = [workbench_n11, workbench_n12, workbench_n13]
}

workbench_n11 : Body {
    form = Call
    call = workbench_n11_call
}

workbench_n11_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n11_a_id, workbench_n11_a_tone, workbench_n11_a_tones]
    slots = [workbench_n11_children]
}

workbench_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "errors"
}

workbench_n11_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n11_a_tone_v
}

workbench_n11_a_tone_v : Binding {
    expression = "count(report.data.errors) > 0"
    dependencies = ["report.data.errors"]
}

workbench_n11_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=error, false=ok, *=neutral"
}

workbench_n11_children : SlotFill {
    slot = "children"
    content = [workbench_n11_text]
}

workbench_n11_text : Body {
    form = TextRuns
    runs = workbench_n11_runs
}

workbench_n11_runs : TextRuns {
    runs = [workbench_n11_r0, workbench_n11_r1]
}

workbench_n11_r0 : Run {
    form = Binding
    binding = workbench_n11_r0_v
}

workbench_n11_r0_v : Binding {
    expression = "count(report.data.errors)"
    dependencies = ["report.data.errors"]
}

workbench_n11_r1 : Run {
    form = Literal
    literal = " errors"
}

workbench_n12 : Body {
    form = Call
    call = workbench_n12_call
}

workbench_n12_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n12_a_id, workbench_n12_a_tone, workbench_n12_a_tones]
    slots = [workbench_n12_children]
}

workbench_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "warnings"
}

workbench_n12_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n12_a_tone_v
}

workbench_n12_a_tone_v : Binding {
    expression = "count(report.data.warnings) > 0"
    dependencies = ["report.data.warnings"]
}

workbench_n12_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
}

workbench_n12_children : SlotFill {
    slot = "children"
    content = [workbench_n12_text]
}

workbench_n12_text : Body {
    form = TextRuns
    runs = workbench_n12_runs
}

workbench_n12_runs : TextRuns {
    runs = [workbench_n12_r0, workbench_n12_r1]
}

workbench_n12_r0 : Run {
    form = Binding
    binding = workbench_n12_r0_v
}

workbench_n12_r0_v : Binding {
    expression = "count(report.data.warnings)"
    dependencies = ["report.data.warnings"]
}

workbench_n12_r1 : Run {
    form = Literal
    literal = " warnings"
}

workbench_n13 : Body {
    form = Call
    call = workbench_n13_call
}

workbench_n13_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n13_a_id, workbench_n13_a_tone, workbench_n13_a_tones]
    slots = [workbench_n13_children]
}

workbench_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "obligations"
}

workbench_n13_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n13_a_tone_v
}

workbench_n13_a_tone_v : Binding {
    expression = "count(report.data.obligations) >= 1"
    dependencies = ["report.data.obligations"]
}

workbench_n13_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
}

workbench_n13_children : SlotFill {
    slot = "children"
    content = [workbench_n13_text]
}

workbench_n13_text : Body {
    form = TextRuns
    runs = workbench_n13_runs
}

workbench_n13_runs : TextRuns {
    runs = [workbench_n13_r0, workbench_n13_r1]
}

workbench_n13_r0 : Run {
    form = Binding
    binding = workbench_n13_r0_v
}

workbench_n13_r0_v : Binding {
    expression = "count(report.data.obligations)"
    dependencies = ["report.data.obligations"]
}

workbench_n13_r1 : Run {
    form = Literal
    literal = " obligations"
}

workbench_n14 : Body {
    form = Query
    query = workbench_n14_query
}

workbench_n14_query : Query {
    source = workbenchScenarios
    as = "scenarios"
    body = workbench_n15
}

workbench_n15 : Body {
    form = Call
    call = workbench_n15_call
}

workbench_n15_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n15_a_id]
    slots = [workbench_n15_children]
}

workbench_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scenarios"
}

workbench_n15_children : SlotFill {
    slot = "children"
    content = [workbench_n15_text]
}

workbench_n15_text : Body {
    form = TextRuns
    runs = workbench_n15_runs
}

workbench_n15_runs : TextRuns {
    runs = [workbench_n15_r0, workbench_n15_r1]
}

workbench_n15_r0 : Run {
    form = Binding
    binding = workbench_n15_r0_v
}

workbench_n15_r0_v : Binding {
    expression = "count(scenarios.data)"
    dependencies = ["scenarios.data"]
}

workbench_n15_r1 : Run {
    form = Literal
    literal = " scenarios"
}
