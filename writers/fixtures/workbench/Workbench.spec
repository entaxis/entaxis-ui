spec 0.1

package workbench

use ui::{Argument, Binding, Body, Call, Component, Element, EventBinding, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, Undo and Redo as secondary buttons of forms that reload them, and its scenarios as a table whose rows hold a chip of the status and a quiet Run button.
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
    component = ui::kit::kitDataTable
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
    content = [workbench_n16, workbench_n17, workbench_n22]
}

workbench_n16 : Body {
    form = Call
    call = workbench_n16_call
}

workbench_n16_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [workbench_n16_a_id]
    slots = [workbench_n16_children]
}

workbench_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

workbench_n16_children : SlotFill {
    slot = "children"
    content = [workbench_n16_text]
}

workbench_n16_text : Body {
    form = TextRuns
    runs = workbench_n16_runs
}

workbench_n16_runs : TextRuns {
    runs = [workbench_n16_r0, workbench_n16_r1]
}

workbench_n16_r0 : Run {
    form = Binding
    binding = workbench_n16_r0_v
}

workbench_n16_r0_v : Binding {
    expression = "count(scenarios.data)"
    dependencies = ["scenarios.data"]
}

workbench_n16_r1 : Run {
    form = Literal
    literal = " scenarios"
}

workbench_n17 : Body {
    form = Element
    element = workbench_n17_el
}

workbench_n17_el : Element {
    id = "head"
    kind = TableRow
    children = [workbench_n18, workbench_n19, workbench_n20, workbench_n21]
}

workbench_n18 : Body {
    form = Call
    call = workbench_n18_call
}

workbench_n18_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n18_a_id]
    slots = [workbench_n18_children]
}

workbench_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

workbench_n18_children : SlotFill {
    slot = "children"
    content = [workbench_n18_text]
}

workbench_n18_text : Body {
    form = TextRuns
    runs = workbench_n18_runs
}

workbench_n18_runs : TextRuns {
    runs = [workbench_n18_r0]
}

workbench_n18_r0 : Run {
    form = Literal
    literal = "Scenario"
}

workbench_n19 : Body {
    form = Call
    call = workbench_n19_call
}

workbench_n19_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n19_a_id]
    slots = [workbench_n19_children]
}

workbench_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

workbench_n19_children : SlotFill {
    slot = "children"
    content = [workbench_n19_text]
}

workbench_n19_text : Body {
    form = TextRuns
    runs = workbench_n19_runs
}

workbench_n19_runs : TextRuns {
    runs = [workbench_n19_r0]
}

workbench_n19_r0 : Run {
    form = Literal
    literal = "Status"
}

workbench_n20 : Body {
    form = Call
    call = workbench_n20_call
}

workbench_n20_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n20_a_id]
    slots = [workbench_n20_children]
}

workbench_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

workbench_n20_children : SlotFill {
    slot = "children"
    content = [workbench_n20_text]
}

workbench_n20_text : Body {
    form = TextRuns
    runs = workbench_n20_runs
}

workbench_n20_runs : TextRuns {
    runs = [workbench_n20_r0]
}

workbench_n20_r0 : Run {
    form = Literal
    literal = "Steps"
}

workbench_n21 : Body {
    form = Call
    call = workbench_n21_call
}

workbench_n21_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n21_a_id]
    slots = [workbench_n21_children]
}

workbench_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n21_children : SlotFill {
    slot = "children"
    content = [workbench_n21_text]
}

workbench_n21_text : Body {
    form = TextRuns
    runs = workbench_n21_runs
}

workbench_n21_runs : TextRuns {
    runs = [workbench_n21_r0]
}

workbench_n21_r0 : Run {
    form = Literal
    literal = "Run"
}

workbench_n22 : Body {
    form = Repeat
    repeat = workbench_n22_repeat
}

workbench_n22_repeat : Repeat {
    collection = workbench_n22_of
    item = "scenario"
    key = workbench_n23_key
    body = workbench_n23
}

workbench_n22_of : Binding {
    expression = "scenarios.data"
    resultType = "List"
    dependencies = ["scenarios.data"]
}

workbench_n23_key : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n23 : Body {
    form = Element
    element = workbench_n23_el
}

workbench_n23_el : Element {
    id = "scenario"
    kind = TableRow
    children = [workbench_n24, workbench_n25, workbench_n27, workbench_n28]
}

workbench_n24 : Body {
    form = Call
    call = workbench_n24_call
}

workbench_n24_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n24_a_id]
    slots = [workbench_n24_children]
}

workbench_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

workbench_n24_children : SlotFill {
    slot = "children"
    content = [workbench_n24_text]
}

workbench_n24_text : Body {
    form = TextRuns
    runs = workbench_n24_runs
}

workbench_n24_runs : TextRuns {
    runs = [workbench_n24_r0]
}

workbench_n24_r0 : Run {
    form = Binding
    binding = workbench_n24_r0_v
}

workbench_n24_r0_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n25 : Body {
    form = Call
    call = workbench_n25_call
}

workbench_n25_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n25_a_id]
    slots = [workbench_n25_children]
}

workbench_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

workbench_n25_children : SlotFill {
    slot = "children"
    content = [workbench_n26]
}

workbench_n26 : Body {
    form = Call
    call = workbench_n26_call
}

workbench_n26_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n26_a_id, workbench_n26_a_tone, workbench_n26_a_tones]
    slots = [workbench_n26_children]
}

workbench_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "chip"
}

workbench_n26_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n26_a_tone_v
}

workbench_n26_a_tone_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}

workbench_n26_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "passed=ok, failed=error, *=neutral"
}

workbench_n26_children : SlotFill {
    slot = "children"
    content = [workbench_n26_text]
}

workbench_n26_text : Body {
    form = TextRuns
    runs = workbench_n26_runs
}

workbench_n26_runs : TextRuns {
    runs = [workbench_n26_r0]
}

workbench_n26_r0 : Run {
    form = Binding
    binding = workbench_n26_r0_v
}

workbench_n26_r0_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}

workbench_n27 : Body {
    form = Call
    call = workbench_n27_call
}

workbench_n27_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n27_a_id]
    slots = [workbench_n27_children]
}

workbench_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

workbench_n27_children : SlotFill {
    slot = "children"
    content = [workbench_n27_text]
}

workbench_n27_text : Body {
    form = TextRuns
    runs = workbench_n27_runs
}

workbench_n27_runs : TextRuns {
    runs = [workbench_n27_r0]
}

workbench_n27_r0 : Run {
    form = Binding
    binding = workbench_n27_r0_v
}

workbench_n27_r0_v : Binding {
    expression = "scenario.steps"
    dependencies = ["scenario.steps"]
}

workbench_n28 : Body {
    form = Call
    call = workbench_n28_call
}

workbench_n28_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n28_a_id]
    slots = [workbench_n28_children]
}

workbench_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n28_children : SlotFill {
    slot = "children"
    content = [workbench_n29]
}

workbench_n29 : Body {
    form = Call
    call = workbench_n29_call
}

workbench_n29_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n29_a_id, workbench_n29_a_label]
    slots = [workbench_n29_children]
    as = "run"
    events = [workbench_n29_submit]
}

workbench_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n29_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Run"
}

workbench_n29_submit : EventBinding {
    event = Submit
    action = workbenchRun
    arguments = [workbench_n29_x_scenario]
    concurrency = Exclusive
}

workbench_n29_x_scenario : Argument {
    parameter = "scenario"
    form = Binding
    value = workbench_n29_x_scenario_v
}

workbench_n29_x_scenario_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n29_children : SlotFill {
    slot = "children"
    content = [workbench_n30]
}

workbench_n30 : Body {
    form = Call
    call = workbench_n30_call
}

workbench_n30_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n30_a_id, workbench_n30_a_variant]
    slots = [workbench_n30_children]
}

workbench_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n30_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "quiet"
}

workbench_n30_children : SlotFill {
    slot = "children"
    content = [workbench_n30_text]
}

workbench_n30_text : Body {
    form = TextRuns
    runs = workbench_n30_runs
}

workbench_n30_runs : TextRuns {
    runs = [workbench_n30_r0]
}

workbench_n30_r0 : Run {
    form = Literal
    literal = "Run"
}
