spec 0.1

package runs

use ui::{Argument, Binding, Body, Call, Component, Message, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The scenarios of a model as rows, each with a button that runs it, which stands in no form, and its status as a badge; and rows that end in a badge of each tone or in a plain value.
runs : Component {
    symbol = "Runs"
    parameters = [runs_p_runLabel]
    body = runs_n0
}

runs_p_runLabel : Parameter {
    name = "runLabel"
    valueType = "Text"
    default = "Run {name}"
}

runs_n0 : Body {
    form = Call
    call = runs_n0_call
}

runs_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [runs_n0_a_id]
    slots = [runs_n0_children]
}

runs_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "runs"
}

runs_n0_children : SlotFill {
    slot = "children"
    content = [runs_n1, runs_n2, runs_n21]
}

runs_n1 : Body {
    form = Call
    call = runs_n1_call
}

runs_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [runs_n1_a_id]
    slots = [runs_n1_children]
}

runs_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

runs_n1_children : SlotFill {
    slot = "children"
    content = [runs_n1_text]
}

runs_n1_text : Body {
    form = TextRuns
    runs = runs_n1_runs
}

runs_n1_runs : TextRuns {
    runs = [runs_n1_r0]
}

runs_n1_r0 : Run {
    form = Literal
    literal = "Runs"
}

runs_n2 : Body {
    form = Call
    call = runs_n2_call
}

runs_n2_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [runs_n2_a_id, runs_n2_a_label]
    slots = [runs_n2_children]
}

runs_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "tones"
}

runs_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Tones"
}

runs_n2_children : SlotFill {
    slot = "children"
    content = [runs_n3, runs_n6, runs_n9, runs_n12, runs_n15, runs_n18]
}

runs_n3 : Body {
    form = Call
    call = runs_n3_call
}

runs_n3_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n3_a_id]
    slots = [runs_n3_children]
}

runs_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "ok"
}

runs_n3_children : SlotFill {
    slot = "children"
    content = [runs_n4, runs_n5]
}

runs_n4 : Body {
    form = Call
    call = runs_n4_call
}

runs_n4_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n4_a_id]
    slots = [runs_n4_children]
}

runs_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n4_children : SlotFill {
    slot = "children"
    content = [runs_n4_text]
}

runs_n4_text : Body {
    form = TextRuns
    runs = runs_n4_runs
}

runs_n4_runs : TextRuns {
    runs = [runs_n4_r0]
}

runs_n4_r0 : Run {
    form = Literal
    literal = "Passed"
}

runs_n5 : Body {
    form = Call
    call = runs_n5_call
}

runs_n5_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n5_a_id, runs_n5_a_tone]
    slots = [runs_n5_children]
}

runs_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n5_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

runs_n5_children : SlotFill {
    slot = "children"
    content = [runs_n5_text]
}

runs_n5_text : Body {
    form = TextRuns
    runs = runs_n5_runs
}

runs_n5_runs : TextRuns {
    runs = [runs_n5_r0]
}

runs_n5_r0 : Run {
    form = Literal
    literal = "ok"
}

runs_n6 : Body {
    form = Call
    call = runs_n6_call
}

runs_n6_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n6_a_id]
    slots = [runs_n6_children]
}

runs_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "info"
}

runs_n6_children : SlotFill {
    slot = "children"
    content = [runs_n7, runs_n8]
}

runs_n7 : Body {
    form = Call
    call = runs_n7_call
}

runs_n7_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n7_a_id]
    slots = [runs_n7_children]
}

runs_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n7_children : SlotFill {
    slot = "children"
    content = [runs_n7_text]
}

runs_n7_text : Body {
    form = TextRuns
    runs = runs_n7_runs
}

runs_n7_runs : TextRuns {
    runs = [runs_n7_r0]
}

runs_n7_r0 : Run {
    form = Literal
    literal = "Running"
}

runs_n8 : Body {
    form = Call
    call = runs_n8_call
}

runs_n8_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n8_a_id, runs_n8_a_tone]
    slots = [runs_n8_children]
}

runs_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n8_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "info"
}

runs_n8_children : SlotFill {
    slot = "children"
    content = [runs_n8_text]
}

runs_n8_text : Body {
    form = TextRuns
    runs = runs_n8_runs
}

runs_n8_runs : TextRuns {
    runs = [runs_n8_r0]
}

runs_n8_r0 : Run {
    form = Literal
    literal = "info"
}

runs_n9 : Body {
    form = Call
    call = runs_n9_call
}

runs_n9_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n9_a_id]
    slots = [runs_n9_children]
}

runs_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "warn"
}

runs_n9_children : SlotFill {
    slot = "children"
    content = [runs_n10, runs_n11]
}

runs_n10 : Body {
    form = Call
    call = runs_n10_call
}

runs_n10_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n10_a_id]
    slots = [runs_n10_children]
}

runs_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n10_children : SlotFill {
    slot = "children"
    content = [runs_n10_text]
}

runs_n10_text : Body {
    form = TextRuns
    runs = runs_n10_runs
}

runs_n10_runs : TextRuns {
    runs = [runs_n10_r0]
}

runs_n10_r0 : Run {
    form = Literal
    literal = "Slow"
}

runs_n11 : Body {
    form = Call
    call = runs_n11_call
}

runs_n11_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n11_a_id, runs_n11_a_tone]
    slots = [runs_n11_children]
}

runs_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n11_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "warn"
}

runs_n11_children : SlotFill {
    slot = "children"
    content = [runs_n11_text]
}

runs_n11_text : Body {
    form = TextRuns
    runs = runs_n11_runs
}

runs_n11_runs : TextRuns {
    runs = [runs_n11_r0]
}

runs_n11_r0 : Run {
    form = Literal
    literal = "warn"
}

runs_n12 : Body {
    form = Call
    call = runs_n12_call
}

runs_n12_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n12_a_id]
    slots = [runs_n12_children]
}

runs_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

runs_n12_children : SlotFill {
    slot = "children"
    content = [runs_n13, runs_n14]
}

runs_n13 : Body {
    form = Call
    call = runs_n13_call
}

runs_n13_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n13_a_id]
    slots = [runs_n13_children]
}

runs_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n13_children : SlotFill {
    slot = "children"
    content = [runs_n13_text]
}

runs_n13_text : Body {
    form = TextRuns
    runs = runs_n13_runs
}

runs_n13_runs : TextRuns {
    runs = [runs_n13_r0]
}

runs_n13_r0 : Run {
    form = Literal
    literal = "Failed"
}

runs_n14 : Body {
    form = Call
    call = runs_n14_call
}

runs_n14_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n14_a_id, runs_n14_a_tone]
    slots = [runs_n14_children]
}

runs_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n14_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "error"
}

runs_n14_children : SlotFill {
    slot = "children"
    content = [runs_n14_text]
}

runs_n14_text : Body {
    form = TextRuns
    runs = runs_n14_runs
}

runs_n14_runs : TextRuns {
    runs = [runs_n14_r0]
}

runs_n14_r0 : Run {
    form = Literal
    literal = "error"
}

runs_n15 : Body {
    form = Call
    call = runs_n15_call
}

runs_n15_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n15_a_id]
    slots = [runs_n15_children]
}

runs_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "neutral"
}

runs_n15_children : SlotFill {
    slot = "children"
    content = [runs_n16, runs_n17]
}

runs_n16 : Body {
    form = Call
    call = runs_n16_call
}

runs_n16_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n16_a_id]
    slots = [runs_n16_children]
}

runs_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n16_children : SlotFill {
    slot = "children"
    content = [runs_n16_text]
}

runs_n16_text : Body {
    form = TextRuns
    runs = runs_n16_runs
}

runs_n16_runs : TextRuns {
    runs = [runs_n16_r0]
}

runs_n16_r0 : Run {
    form = Literal
    literal = "Unknown"
}

runs_n17 : Body {
    form = Call
    call = runs_n17_call
}

runs_n17_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n17_a_id]
    slots = [runs_n17_children]
}

runs_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n17_children : SlotFill {
    slot = "children"
    content = [runs_n17_text]
}

runs_n17_text : Body {
    form = TextRuns
    runs = runs_n17_runs
}

runs_n17_runs : TextRuns {
    runs = [runs_n17_r0]
}

runs_n17_r0 : Run {
    form = Literal
    literal = "neutral"
}

runs_n18 : Body {
    form = Call
    call = runs_n18_call
}

runs_n18_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n18_a_id]
    slots = [runs_n18_children]
}

runs_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "plain"
}

runs_n18_children : SlotFill {
    slot = "children"
    content = [runs_n19, runs_n20]
}

runs_n19 : Body {
    form = Call
    call = runs_n19_call
}

runs_n19_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n19_a_id]
    slots = [runs_n19_children]
}

runs_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n19_children : SlotFill {
    slot = "children"
    content = [runs_n19_text]
}

runs_n19_text : Body {
    form = TextRuns
    runs = runs_n19_runs
}

runs_n19_runs : TextRuns {
    runs = [runs_n19_r0]
}

runs_n19_r0 : Run {
    form = Literal
    literal = "Plain"
}

runs_n20 : Body {
    form = Call
    call = runs_n20_call
}

runs_n20_call : Call {
    component = ui::kit::kitParagraph
    arguments = [runs_n20_a_id]
    slots = [runs_n20_children]
}

runs_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

runs_n20_children : SlotFill {
    slot = "children"
    content = [runs_n20_text]
}

runs_n20_text : Body {
    form = TextRuns
    runs = runs_n20_runs
}

runs_n20_runs : TextRuns {
    runs = [runs_n20_r0]
}

runs_n20_r0 : Run {
    form = Literal
    literal = "a value"
}

runs_n21 : Body {
    form = Query
    query = runs_n21_query
}

runs_n21_query : Query {
    source = runList
    as = "list"
    body = runs_n22
}

runs_n22 : Body {
    form = Call
    call = runs_n22_call
}

runs_n22_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [runs_n22_a_id, runs_n22_a_label]
    slots = [runs_n22_children]
}

runs_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "list"
}

runs_n22_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Scenarios"
}

runs_n22_children : SlotFill {
    slot = "children"
    content = [runs_n23]
}

runs_n23 : Body {
    form = Repeat
    repeat = runs_n23_repeat
}

runs_n23_repeat : Repeat {
    collection = runs_n23_of
    item = "scenario"
    key = runs_n24_key
    body = runs_n24
}

runs_n23_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

runs_n24_key : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

runs_n24 : Body {
    form = Call
    call = runs_n24_call
}

runs_n24_call : Call {
    component = ui::kit::kitInline
    arguments = [runs_n24_a_id]
    slots = [runs_n24_children]
}

runs_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scenario"
}

runs_n24_children : SlotFill {
    slot = "children"
    content = [runs_n25, runs_n26, runs_n27]
}

runs_n25 : Body {
    form = Call
    call = runs_n25_call
}

runs_n25_call : Call {
    component = ui::kit::kitLabel
    arguments = [runs_n25_a_id]
    slots = [runs_n25_children]
}

runs_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

runs_n25_children : SlotFill {
    slot = "children"
    content = [runs_n25_text]
}

runs_n25_text : Body {
    form = TextRuns
    runs = runs_n25_runs
}

runs_n25_runs : TextRuns {
    runs = [runs_n25_r0]
}

runs_n25_r0 : Run {
    form = Binding
    binding = runs_n25_r0_v
}

runs_n25_r0_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

runs_n26 : Body {
    form = Call
    call = runs_n26_call
}

runs_n26_call : Call {
    component = runButton
    arguments = [runs_n26_a_id, runs_n26_a_scenario, runs_n26_a_label]
    slots = [runs_n26_children]
}

runs_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

runs_n26_a_scenario : Argument {
    parameter = "scenario"
    form = Binding
    value = runs_n26_a_scenario_v
}

runs_n26_a_scenario_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

runs_n26_a_label : Argument {
    parameter = "label"
    form = Message
    message = runs_n26_a_label_message
}

runs_n26_a_label_message : Message {
    key = "runLabel"
    arguments = [runs_n26_a_label_message_name]
}

runs_n26_a_label_message_name : Argument {
    parameter = "name"
    form = Binding
    value = runs_n26_a_label_message_name_v
}

runs_n26_a_label_message_name_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

runs_n26_children : SlotFill {
    slot = "children"
    content = [runs_n26_text]
}

runs_n26_text : Body {
    form = TextRuns
    runs = runs_n26_runs
}

runs_n26_runs : TextRuns {
    runs = [runs_n26_r0]
}

runs_n26_r0 : Run {
    form = Literal
    literal = "Run"
}

runs_n27 : Body {
    form = Call
    call = runs_n27_call
}

runs_n27_call : Call {
    component = ui::kit::kitBadge
    arguments = [runs_n27_a_id, runs_n27_a_tone, runs_n27_a_tones]
    slots = [runs_n27_children]
}

runs_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

runs_n27_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = runs_n27_a_tone_v
}

runs_n27_a_tone_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}

runs_n27_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "passed=ok, failed=error, *=neutral"
}

runs_n27_children : SlotFill {
    slot = "children"
    content = [runs_n27_text]
}

runs_n27_text : Body {
    form = TextRuns
    runs = runs_n27_runs
}

runs_n27_runs : TextRuns {
    runs = [runs_n27_r0]
}

runs_n27_r0 : Run {
    form = Binding
    binding = runs_n27_r0_v
}

runs_n27_r0_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}
