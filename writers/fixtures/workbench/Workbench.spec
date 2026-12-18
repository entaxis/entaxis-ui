spec 0.1

package workbench

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Run, SlotFill, TextRuns}

# A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, and the number of its scenarios.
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
    content = [workbench_n1, workbench_n2, workbench_n4, workbench_n9]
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
    component = ui::kit::kitInline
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
    content = [workbench_n3]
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
    form = Query
    query = workbench_n4_query
}

workbench_n4_query : Query {
    source = workbenchDiagnostics
    as = "report"
    body = workbench_n5
}

workbench_n5 : Body {
    form = Call
    call = workbench_n5_call
}

workbench_n5_call : Call {
    component = ui::kit::kitChipRow
    arguments = [workbench_n5_a_id, workbench_n5_a_label]
    slots = [workbench_n5_children]
}

workbench_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "summary"
}

workbench_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Diagnostics"
}

workbench_n5_children : SlotFill {
    slot = "children"
    content = [workbench_n6, workbench_n7, workbench_n8]
}

workbench_n6 : Body {
    form = Call
    call = workbench_n6_call
}

workbench_n6_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n6_a_id, workbench_n6_a_tone, workbench_n6_a_tones]
    slots = [workbench_n6_children]
}

workbench_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "errors"
}

workbench_n6_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n6_a_tone_v
}

workbench_n6_a_tone_v : Binding {
    expression = "count(report.data.errors) > 0"
    dependencies = ["report.data.errors"]
}

workbench_n6_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=error, false=ok, *=neutral"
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
    runs = [workbench_n6_r0, workbench_n6_r1]
}

workbench_n6_r0 : Run {
    form = Binding
    binding = workbench_n6_r0_v
}

workbench_n6_r0_v : Binding {
    expression = "count(report.data.errors)"
    dependencies = ["report.data.errors"]
}

workbench_n6_r1 : Run {
    form = Literal
    literal = " errors"
}

workbench_n7 : Body {
    form = Call
    call = workbench_n7_call
}

workbench_n7_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n7_a_id, workbench_n7_a_tone, workbench_n7_a_tones]
    slots = [workbench_n7_children]
}

workbench_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "warnings"
}

workbench_n7_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n7_a_tone_v
}

workbench_n7_a_tone_v : Binding {
    expression = "count(report.data.warnings) > 0"
    dependencies = ["report.data.warnings"]
}

workbench_n7_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
}

workbench_n7_children : SlotFill {
    slot = "children"
    content = [workbench_n7_text]
}

workbench_n7_text : Body {
    form = TextRuns
    runs = workbench_n7_runs
}

workbench_n7_runs : TextRuns {
    runs = [workbench_n7_r0, workbench_n7_r1]
}

workbench_n7_r0 : Run {
    form = Binding
    binding = workbench_n7_r0_v
}

workbench_n7_r0_v : Binding {
    expression = "count(report.data.warnings)"
    dependencies = ["report.data.warnings"]
}

workbench_n7_r1 : Run {
    form = Literal
    literal = " warnings"
}

workbench_n8 : Body {
    form = Call
    call = workbench_n8_call
}

workbench_n8_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n8_a_id, workbench_n8_a_tone, workbench_n8_a_tones]
    slots = [workbench_n8_children]
}

workbench_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "obligations"
}

workbench_n8_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n8_a_tone_v
}

workbench_n8_a_tone_v : Binding {
    expression = "count(report.data.obligations) >= 1"
    dependencies = ["report.data.obligations"]
}

workbench_n8_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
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
    runs = [workbench_n8_r0, workbench_n8_r1]
}

workbench_n8_r0 : Run {
    form = Binding
    binding = workbench_n8_r0_v
}

workbench_n8_r0_v : Binding {
    expression = "count(report.data.obligations)"
    dependencies = ["report.data.obligations"]
}

workbench_n8_r1 : Run {
    form = Literal
    literal = " obligations"
}

workbench_n9 : Body {
    form = Query
    query = workbench_n9_query
}

workbench_n9_query : Query {
    source = workbenchScenarios
    as = "scenarios"
    body = workbench_n10
}

workbench_n10 : Body {
    form = Call
    call = workbench_n10_call
}

workbench_n10_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n10_a_id]
    slots = [workbench_n10_children]
}

workbench_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scenarios"
}

workbench_n10_children : SlotFill {
    slot = "children"
    content = [workbench_n10_text]
}

workbench_n10_text : Body {
    form = TextRuns
    runs = workbench_n10_runs
}

workbench_n10_runs : TextRuns {
    runs = [workbench_n10_r0, workbench_n10_r1]
}

workbench_n10_r0 : Run {
    form = Binding
    binding = workbench_n10_r0_v
}

workbench_n10_r0_v : Binding {
    expression = "count(scenarios.data)"
    dependencies = ["scenarios.data"]
}

workbench_n10_r1 : Run {
    form = Literal
    literal = " scenarios"
}
