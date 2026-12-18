spec 0.1

package workbench

use ui::{Argument, Binding, Body, Call, Component, Element, EventBinding, Message, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# A workbench of a model as entaxis-studio shows one, with the number of its types known when the page is built, its diagnostics as chips that count them and take a tone when a count is not zero, beside a chip of the share of its obligations decided, toned by a comparison with a decimal, Undo and Redo as secondary buttons of forms that reload them, a seed of the simulation as a whole number of spec-model/2 that a form sends exactly and shows as the service answers it, the events of a list without a lifecycle as disclosures available without a note, one given available false and one given none, beside a row whose notes alone say which is available, Publish available while the model has no errors and Export always, and its scenarios as a table whose rows hold a chip of the status, a chip of the time its last run took, toned by a comparison with a duration, and a quiet Run button, whose form and button the message runLabel names by the row's scenario while the button shows Run; and a plan of spec-model/2, a priority, a list of levels and a map of rates keyed by priority, each a Choice that names its closed set, so the service takes each member whole; and a generic fire form whose parameters arrive in the data, each a Choice whose closed set is the parameter's enum, named by the data.
workbench : Component {
    symbol = "Workbench"
    parameters = [workbench_p_service, workbench_p_runLabel]
    body = workbench_n0
}

workbench_p_service : Parameter {
    name = "service"
    valueType = "ui::Service"
}

workbench_p_runLabel : Parameter {
    name = "runLabel"
    valueType = "Text"
    default = "Run {name}"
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
    content = [workbench_n1, workbench_n2, workbench_n13, workbench_n22, workbench_n27, workbench_n33, workbench_n39, workbench_n59, workbench_n75]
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
    content = [workbench_n3, workbench_n4, workbench_n9]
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
    form = Call
    call = workbench_n9_call
}

workbench_n9_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n9_a_id, workbench_n9_a_label]
    slots = [workbench_n9_children]
    as = "seed"
    events = [workbench_n9_submit]
}

workbench_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "seed"
}

workbench_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Seed"
}

workbench_n9_submit : EventBinding {
    event = Submit
    action = workbenchSeed
    arguments = [workbench_n9_x_args]
    concurrency = Exclusive
}

workbench_n9_x_args : Argument {
    parameter = "args"
    form = Binding
    value = workbench_n9_x_args_v
}

workbench_n9_x_args_v : Binding {
    expression = "seed.draft"
    dependencies = ["seed.draft"]
}

workbench_n9_children : SlotFill {
    slot = "children"
    content = [workbench_n10, workbench_n11, workbench_n12]
}

workbench_n10 : Body {
    form = Call
    call = workbench_n10_call
}

workbench_n10_call : Call {
    component = ui::kit::kitIntegerField
    arguments = [workbench_n10_a_id, workbench_n10_a_name, workbench_n10_a_label]
    slots = [workbench_n10_children]
}

workbench_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

workbench_n10_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "seed"
}

workbench_n10_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Seed"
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
    runs = [workbench_n10_r0]
}

workbench_n10_r0 : Run {
    form = Literal
    literal = "A whole number, such as -12"
}

workbench_n11 : Body {
    form = Call
    call = workbench_n11_call
}

workbench_n11_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n11_a_id, workbench_n11_a_variant]
    slots = [workbench_n11_children]
}

workbench_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n11_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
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
    runs = [workbench_n11_r0]
}

workbench_n11_r0 : Run {
    form = Literal
    literal = "Set seed"
}

workbench_n12 : Body {
    form = Call
    call = workbench_n12_call
}

workbench_n12_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n12_a_id]
    slots = [workbench_n12_children]
}

workbench_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "set"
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
    runs = [workbench_n12_r0]
}

workbench_n12_r0 : Run {
    form = Binding
    binding = workbench_n12_r0_v
}

workbench_n12_r0_v : Binding {
    expression = "seed.answer.seed"
    dependencies = ["seed.answer.seed"]
}

workbench_n13 : Body {
    form = Call
    call = workbench_n13_call
}

workbench_n13_call : Call {
    component = ui::kit::kitActionRow
    arguments = [workbench_n13_a_id]
    slots = [workbench_n13_children]
}

workbench_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events"
}

workbench_n13_children : SlotFill {
    slot = "children"
    content = [workbench_n14, workbench_n16, workbench_n18, workbench_n20]
}

workbench_n14 : Body {
    form = Call
    call = workbench_n14_call
}

workbench_n14_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n14_a_id, workbench_n14_a_label, workbench_n14_a_available]
    slots = [workbench_n14_children]
}

workbench_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "add"
}

workbench_n14_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "add"
}

workbench_n14_a_available : Argument {
    parameter = "available"
    form = Binding
    value = workbench_n14_a_available_v
}

workbench_n14_a_available_v : Binding {
    expression = "true"
}

workbench_n14_children : SlotFill {
    slot = "children"
    content = [workbench_n15]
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
    literal = "body"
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
    runs = [workbench_n15_r0]
}

workbench_n15_r0 : Run {
    form = Literal
    literal = "Adds an item to the list."
}

workbench_n16 : Body {
    form = Call
    call = workbench_n16_call
}

workbench_n16_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n16_a_id, workbench_n16_a_label, workbench_n16_a_available]
    slots = [workbench_n16_children]
}

workbench_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "clear"
}

workbench_n16_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "clear"
}

workbench_n16_a_available : Argument {
    parameter = "available"
    form = Binding
    value = workbench_n16_a_available_v
}

workbench_n16_a_available_v : Binding {
    expression = "true"
}

workbench_n16_children : SlotFill {
    slot = "children"
    content = [workbench_n17]
}

workbench_n17 : Body {
    form = Call
    call = workbench_n17_call
}

workbench_n17_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n17_a_id]
    slots = [workbench_n17_children]
}

workbench_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

workbench_n17_children : SlotFill {
    slot = "children"
    content = [workbench_n17_text]
}

workbench_n17_text : Body {
    form = TextRuns
    runs = workbench_n17_runs
}

workbench_n17_runs : TextRuns {
    runs = [workbench_n17_r0]
}

workbench_n17_r0 : Run {
    form = Literal
    literal = "Clears the list."
}

workbench_n18 : Body {
    form = Call
    call = workbench_n18_call
}

workbench_n18_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n18_a_id, workbench_n18_a_label, workbench_n18_a_available]
    slots = [workbench_n18_children]
}

workbench_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "archive"
}

workbench_n18_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "archive"
}

workbench_n18_a_available : Argument {
    parameter = "available"
    form = Binding
    value = workbench_n18_a_available_v
}

workbench_n18_a_available_v : Binding {
    expression = "false"
}

workbench_n18_children : SlotFill {
    slot = "children"
    content = [workbench_n19]
}

workbench_n19 : Body {
    form = Call
    call = workbench_n19_call
}

workbench_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n19_a_id]
    slots = [workbench_n19_children]
}

workbench_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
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
    literal = "Archives the list."
}

workbench_n20 : Body {
    form = Call
    call = workbench_n20_call
}

workbench_n20_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n20_a_id, workbench_n20_a_label]
    slots = [workbench_n20_children]
}

workbench_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "purge"
}

workbench_n20_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "purge"
}

workbench_n20_children : SlotFill {
    slot = "children"
    content = [workbench_n21]
}

workbench_n21 : Body {
    form = Call
    call = workbench_n21_call
}

workbench_n21_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n21_a_id]
    slots = [workbench_n21_children]
}

workbench_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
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
    literal = "Purges the list."
}

workbench_n22 : Body {
    form = Call
    call = workbench_n22_call
}

workbench_n22_call : Call {
    component = ui::kit::kitActionRow
    arguments = [workbench_n22_a_id]
    slots = [workbench_n22_children]
}

workbench_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "noted"
}

workbench_n22_children : SlotFill {
    slot = "children"
    content = [workbench_n23, workbench_n25]
}

workbench_n23 : Body {
    form = Call
    call = workbench_n23_call
}

workbench_n23_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n23_a_id, workbench_n23_a_label]
    slots = [workbench_n23_children]
}

workbench_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

workbench_n23_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "open"
}

workbench_n23_children : SlotFill {
    slot = "children"
    content = [workbench_n24]
}

workbench_n24 : Body {
    form = Call
    call = workbench_n24_call
}

workbench_n24_call : Call {
    component = ui::kit::kitAvailable
    arguments = [workbench_n24_a_id]
    slots = [workbench_n24_children]
}

workbench_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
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
    form = Literal
    literal = "Available in Draft"
}

workbench_n25 : Body {
    form = Call
    call = workbench_n25_call
}

workbench_n25_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n25_a_id, workbench_n25_a_label]
    slots = [workbench_n25_children]
}

workbench_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "close"
}

workbench_n25_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "close"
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
    component = ui::kit::kitUnavailable
    arguments = [workbench_n26_a_id]
    slots = [workbench_n26_children]
}

workbench_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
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
    form = Literal
    literal = "No transition on close from Draft"
}

workbench_n27 : Body {
    form = Query
    query = workbench_n27_query
}

workbench_n27_query : Query {
    source = workbenchDiagnostics
    as = "report"
    body = workbench_n28
}

workbench_n28 : Body {
    form = Call
    call = workbench_n28_call
}

workbench_n28_call : Call {
    component = ui::kit::kitChipRow
    arguments = [workbench_n28_a_id, workbench_n28_a_label]
    slots = [workbench_n28_children]
}

workbench_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "summary"
}

workbench_n28_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Diagnostics"
}

workbench_n28_children : SlotFill {
    slot = "children"
    content = [workbench_n29, workbench_n30, workbench_n31, workbench_n32]
}

workbench_n29 : Body {
    form = Call
    call = workbench_n29_call
}

workbench_n29_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n29_a_id, workbench_n29_a_tone, workbench_n29_a_tones]
    slots = [workbench_n29_children]
}

workbench_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "errors"
}

workbench_n29_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n29_a_tone_v
}

workbench_n29_a_tone_v : Binding {
    expression = "count(report.data.errors) > 0"
    dependencies = ["report.data.errors"]
}

workbench_n29_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=error, false=ok, *=neutral"
}

workbench_n29_children : SlotFill {
    slot = "children"
    content = [workbench_n29_text]
}

workbench_n29_text : Body {
    form = TextRuns
    runs = workbench_n29_runs
}

workbench_n29_runs : TextRuns {
    runs = [workbench_n29_r0, workbench_n29_r1]
}

workbench_n29_r0 : Run {
    form = Binding
    binding = workbench_n29_r0_v
}

workbench_n29_r0_v : Binding {
    expression = "count(report.data.errors)"
    dependencies = ["report.data.errors"]
}

workbench_n29_r1 : Run {
    form = Literal
    literal = " errors"
}

workbench_n30 : Body {
    form = Call
    call = workbench_n30_call
}

workbench_n30_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n30_a_id, workbench_n30_a_tone, workbench_n30_a_tones]
    slots = [workbench_n30_children]
}

workbench_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "warnings"
}

workbench_n30_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n30_a_tone_v
}

workbench_n30_a_tone_v : Binding {
    expression = "count(report.data.warnings) > 0"
    dependencies = ["report.data.warnings"]
}

workbench_n30_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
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
    runs = [workbench_n30_r0, workbench_n30_r1]
}

workbench_n30_r0 : Run {
    form = Binding
    binding = workbench_n30_r0_v
}

workbench_n30_r0_v : Binding {
    expression = "count(report.data.warnings)"
    dependencies = ["report.data.warnings"]
}

workbench_n30_r1 : Run {
    form = Literal
    literal = " warnings"
}

workbench_n31 : Body {
    form = Call
    call = workbench_n31_call
}

workbench_n31_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n31_a_id, workbench_n31_a_tone, workbench_n31_a_tones]
    slots = [workbench_n31_children]
}

workbench_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "obligations"
}

workbench_n31_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n31_a_tone_v
}

workbench_n31_a_tone_v : Binding {
    expression = "count(report.data.obligations) >= 1"
    dependencies = ["report.data.obligations"]
}

workbench_n31_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
}

workbench_n31_children : SlotFill {
    slot = "children"
    content = [workbench_n31_text]
}

workbench_n31_text : Body {
    form = TextRuns
    runs = workbench_n31_runs
}

workbench_n31_runs : TextRuns {
    runs = [workbench_n31_r0, workbench_n31_r1]
}

workbench_n31_r0 : Run {
    form = Binding
    binding = workbench_n31_r0_v
}

workbench_n31_r0_v : Binding {
    expression = "count(report.data.obligations)"
    dependencies = ["report.data.obligations"]
}

workbench_n31_r1 : Run {
    form = Literal
    literal = " obligations"
}

workbench_n32 : Body {
    form = Call
    call = workbench_n32_call
}

workbench_n32_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n32_a_id, workbench_n32_a_tone, workbench_n32_a_tones]
    slots = [workbench_n32_children]
}

workbench_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "decided"
}

workbench_n32_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n32_a_tone_v
}

workbench_n32_a_tone_v : Binding {
    expression = "report.data.decided >= 0.75"
    dependencies = ["report.data.decided"]
}

workbench_n32_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=ok, false=warn, *=neutral"
}

workbench_n32_children : SlotFill {
    slot = "children"
    content = [workbench_n32_text]
}

workbench_n32_text : Body {
    form = TextRuns
    runs = workbench_n32_runs
}

workbench_n32_runs : TextRuns {
    runs = [workbench_n32_r0, workbench_n32_r1]
}

workbench_n32_r0 : Run {
    form = Binding
    binding = workbench_n32_r0_v
}

workbench_n32_r0_v : Binding {
    expression = "report.data.decided"
    dependencies = ["report.data.decided"]
}

workbench_n32_r1 : Run {
    form = Literal
    literal = " decided"
}

workbench_n33 : Body {
    form = Query
    query = workbench_n33_query
}

workbench_n33_query : Query {
    source = workbenchDiagnostics
    as = "health"
    body = workbench_n34
}

workbench_n34 : Body {
    form = Call
    call = workbench_n34_call
}

workbench_n34_call : Call {
    component = ui::kit::kitActionRow
    arguments = [workbench_n34_a_id]
    slots = [workbench_n34_children]
}

workbench_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "release"
}

workbench_n34_children : SlotFill {
    slot = "children"
    content = [workbench_n35, workbench_n37]
}

workbench_n35 : Body {
    form = Call
    call = workbench_n35_call
}

workbench_n35_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n35_a_id, workbench_n35_a_label, workbench_n35_a_available]
    slots = [workbench_n35_children]
}

workbench_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "publish"
}

workbench_n35_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Publish"
}

workbench_n35_a_available : Argument {
    parameter = "available"
    form = Binding
    value = workbench_n35_a_available_v
}

workbench_n35_a_available_v : Binding {
    expression = "count(health.data.errors) == 0"
    dependencies = ["health.data.errors"]
}

workbench_n35_children : SlotFill {
    slot = "children"
    content = [workbench_n36]
}

workbench_n36 : Body {
    form = Call
    call = workbench_n36_call
}

workbench_n36_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n36_a_id]
    slots = [workbench_n36_children]
}

workbench_n36_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

workbench_n36_children : SlotFill {
    slot = "children"
    content = [workbench_n36_text]
}

workbench_n36_text : Body {
    form = TextRuns
    runs = workbench_n36_runs
}

workbench_n36_runs : TextRuns {
    runs = [workbench_n36_r0]
}

workbench_n36_r0 : Run {
    form = Literal
    literal = "Publishes the model, which has no errors."
}

workbench_n37 : Body {
    form = Call
    call = workbench_n37_call
}

workbench_n37_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [workbench_n37_a_id, workbench_n37_a_label, workbench_n37_a_available]
    slots = [workbench_n37_children]
}

workbench_n37_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "export"
}

workbench_n37_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Export"
}

workbench_n37_a_available : Argument {
    parameter = "available"
    form = Binding
    value = workbench_n37_a_available_v
}

workbench_n37_a_available_v : Binding {
    expression = "true"
}

workbench_n37_children : SlotFill {
    slot = "children"
    content = [workbench_n38]
}

workbench_n38 : Body {
    form = Call
    call = workbench_n38_call
}

workbench_n38_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n38_a_id]
    slots = [workbench_n38_children]
}

workbench_n38_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

workbench_n38_children : SlotFill {
    slot = "children"
    content = [workbench_n38_text]
}

workbench_n38_text : Body {
    form = TextRuns
    runs = workbench_n38_runs
}

workbench_n38_runs : TextRuns {
    runs = [workbench_n38_r0]
}

workbench_n38_r0 : Run {
    form = Literal
    literal = "Exports the model as it is."
}

workbench_n39 : Body {
    form = Query
    query = workbench_n39_query
}

workbench_n39_query : Query {
    source = workbenchScenarios
    as = "scenarios"
    body = workbench_n40
}

workbench_n40 : Body {
    form = Call
    call = workbench_n40_call
}

workbench_n40_call : Call {
    component = ui::kit::kitDataTable
    arguments = [workbench_n40_a_id]
    slots = [workbench_n40_children]
}

workbench_n40_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scenarios"
}

workbench_n40_children : SlotFill {
    slot = "children"
    content = [workbench_n41, workbench_n42, workbench_n48]
}

workbench_n41 : Body {
    form = Call
    call = workbench_n41_call
}

workbench_n41_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [workbench_n41_a_id]
    slots = [workbench_n41_children]
}

workbench_n41_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

workbench_n41_children : SlotFill {
    slot = "children"
    content = [workbench_n41_text]
}

workbench_n41_text : Body {
    form = TextRuns
    runs = workbench_n41_runs
}

workbench_n41_runs : TextRuns {
    runs = [workbench_n41_r0, workbench_n41_r1]
}

workbench_n41_r0 : Run {
    form = Binding
    binding = workbench_n41_r0_v
}

workbench_n41_r0_v : Binding {
    expression = "count(scenarios.data)"
    dependencies = ["scenarios.data"]
}

workbench_n41_r1 : Run {
    form = Literal
    literal = " scenarios"
}

workbench_n42 : Body {
    form = Element
    element = workbench_n42_el
}

workbench_n42_el : Element {
    id = "head"
    kind = TableRow
    children = [workbench_n43, workbench_n44, workbench_n45, workbench_n46, workbench_n47]
}

workbench_n43 : Body {
    form = Call
    call = workbench_n43_call
}

workbench_n43_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n43_a_id]
    slots = [workbench_n43_children]
}

workbench_n43_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

workbench_n43_children : SlotFill {
    slot = "children"
    content = [workbench_n43_text]
}

workbench_n43_text : Body {
    form = TextRuns
    runs = workbench_n43_runs
}

workbench_n43_runs : TextRuns {
    runs = [workbench_n43_r0]
}

workbench_n43_r0 : Run {
    form = Literal
    literal = "Scenario"
}

workbench_n44 : Body {
    form = Call
    call = workbench_n44_call
}

workbench_n44_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n44_a_id]
    slots = [workbench_n44_children]
}

workbench_n44_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

workbench_n44_children : SlotFill {
    slot = "children"
    content = [workbench_n44_text]
}

workbench_n44_text : Body {
    form = TextRuns
    runs = workbench_n44_runs
}

workbench_n44_runs : TextRuns {
    runs = [workbench_n44_r0]
}

workbench_n44_r0 : Run {
    form = Literal
    literal = "Status"
}

workbench_n45 : Body {
    form = Call
    call = workbench_n45_call
}

workbench_n45_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n45_a_id]
    slots = [workbench_n45_children]
}

workbench_n45_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

workbench_n45_children : SlotFill {
    slot = "children"
    content = [workbench_n45_text]
}

workbench_n45_text : Body {
    form = TextRuns
    runs = workbench_n45_runs
}

workbench_n45_runs : TextRuns {
    runs = [workbench_n45_r0]
}

workbench_n45_r0 : Run {
    form = Literal
    literal = "Steps"
}

workbench_n46 : Body {
    form = Call
    call = workbench_n46_call
}

workbench_n46_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n46_a_id]
    slots = [workbench_n46_children]
}

workbench_n46_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "took"
}

workbench_n46_children : SlotFill {
    slot = "children"
    content = [workbench_n46_text]
}

workbench_n46_text : Body {
    form = TextRuns
    runs = workbench_n46_runs
}

workbench_n46_runs : TextRuns {
    runs = [workbench_n46_r0]
}

workbench_n46_r0 : Run {
    form = Literal
    literal = "Time"
}

workbench_n47 : Body {
    form = Call
    call = workbench_n47_call
}

workbench_n47_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [workbench_n47_a_id]
    slots = [workbench_n47_children]
}

workbench_n47_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n47_children : SlotFill {
    slot = "children"
    content = [workbench_n47_text]
}

workbench_n47_text : Body {
    form = TextRuns
    runs = workbench_n47_runs
}

workbench_n47_runs : TextRuns {
    runs = [workbench_n47_r0]
}

workbench_n47_r0 : Run {
    form = Literal
    literal = "Run"
}

workbench_n48 : Body {
    form = Repeat
    repeat = workbench_n48_repeat
}

workbench_n48_repeat : Repeat {
    collection = workbench_n48_of
    item = "scenario"
    key = workbench_n49_key
    body = workbench_n49
}

workbench_n48_of : Binding {
    expression = "scenarios.data"
    resultType = "List"
    dependencies = ["scenarios.data"]
}

workbench_n49_key : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n49 : Body {
    form = Element
    element = workbench_n49_el
}

workbench_n49_el : Element {
    id = "scenario"
    kind = TableRow
    children = [workbench_n50, workbench_n51, workbench_n53, workbench_n54, workbench_n56]
}

workbench_n50 : Body {
    form = Call
    call = workbench_n50_call
}

workbench_n50_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n50_a_id]
    slots = [workbench_n50_children]
}

workbench_n50_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

workbench_n50_children : SlotFill {
    slot = "children"
    content = [workbench_n50_text]
}

workbench_n50_text : Body {
    form = TextRuns
    runs = workbench_n50_runs
}

workbench_n50_runs : TextRuns {
    runs = [workbench_n50_r0]
}

workbench_n50_r0 : Run {
    form = Binding
    binding = workbench_n50_r0_v
}

workbench_n50_r0_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n51 : Body {
    form = Call
    call = workbench_n51_call
}

workbench_n51_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n51_a_id]
    slots = [workbench_n51_children]
}

workbench_n51_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

workbench_n51_children : SlotFill {
    slot = "children"
    content = [workbench_n52]
}

workbench_n52 : Body {
    form = Call
    call = workbench_n52_call
}

workbench_n52_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n52_a_id, workbench_n52_a_tone, workbench_n52_a_tones]
    slots = [workbench_n52_children]
}

workbench_n52_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "chip"
}

workbench_n52_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n52_a_tone_v
}

workbench_n52_a_tone_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}

workbench_n52_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "passed=ok, failed=error, *=neutral"
}

workbench_n52_children : SlotFill {
    slot = "children"
    content = [workbench_n52_text]
}

workbench_n52_text : Body {
    form = TextRuns
    runs = workbench_n52_runs
}

workbench_n52_runs : TextRuns {
    runs = [workbench_n52_r0]
}

workbench_n52_r0 : Run {
    form = Binding
    binding = workbench_n52_r0_v
}

workbench_n52_r0_v : Binding {
    expression = "scenario.status"
    dependencies = ["scenario.status"]
}

workbench_n53 : Body {
    form = Call
    call = workbench_n53_call
}

workbench_n53_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n53_a_id]
    slots = [workbench_n53_children]
}

workbench_n53_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

workbench_n53_children : SlotFill {
    slot = "children"
    content = [workbench_n53_text]
}

workbench_n53_text : Body {
    form = TextRuns
    runs = workbench_n53_runs
}

workbench_n53_runs : TextRuns {
    runs = [workbench_n53_r0]
}

workbench_n53_r0 : Run {
    form = Binding
    binding = workbench_n53_r0_v
}

workbench_n53_r0_v : Binding {
    expression = "scenario.steps"
    dependencies = ["scenario.steps"]
}

workbench_n54 : Body {
    form = Call
    call = workbench_n54_call
}

workbench_n54_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n54_a_id]
    slots = [workbench_n54_children]
}

workbench_n54_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "took"
}

workbench_n54_children : SlotFill {
    slot = "children"
    content = [workbench_n55]
}

workbench_n55 : Body {
    form = Call
    call = workbench_n55_call
}

workbench_n55_call : Call {
    component = ui::kit::kitBadge
    arguments = [workbench_n55_a_id, workbench_n55_a_tone, workbench_n55_a_tones]
    slots = [workbench_n55_children]
}

workbench_n55_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "chip"
}

workbench_n55_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = workbench_n55_a_tone_v
}

workbench_n55_a_tone_v : Binding {
    expression = "scenario.took > 1500ms"
    dependencies = ["scenario.took"]
}

workbench_n55_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=warn, false=ok, *=neutral"
}

workbench_n55_children : SlotFill {
    slot = "children"
    content = [workbench_n55_text]
}

workbench_n55_text : Body {
    form = TextRuns
    runs = workbench_n55_runs
}

workbench_n55_runs : TextRuns {
    runs = [workbench_n55_r0]
}

workbench_n55_r0 : Run {
    form = Binding
    binding = workbench_n55_r0_v
}

workbench_n55_r0_v : Binding {
    expression = "scenario.took"
    dependencies = ["scenario.took"]
}

workbench_n56 : Body {
    form = Call
    call = workbench_n56_call
}

workbench_n56_call : Call {
    component = ui::kit::kitTableCell
    arguments = [workbench_n56_a_id]
    slots = [workbench_n56_children]
}

workbench_n56_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n56_children : SlotFill {
    slot = "children"
    content = [workbench_n57]
}

workbench_n57 : Body {
    form = Call
    call = workbench_n57_call
}

workbench_n57_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n57_a_id, workbench_n57_a_label]
    slots = [workbench_n57_children]
    as = "run"
    events = [workbench_n57_submit]
}

workbench_n57_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run"
}

workbench_n57_a_label : Argument {
    parameter = "label"
    form = Message
    message = workbench_n57_a_label_message
}

workbench_n57_a_label_message : Message {
    key = "runLabel"
    arguments = [workbench_n57_a_label_message_name]
}

workbench_n57_a_label_message_name : Argument {
    parameter = "name"
    form = Binding
    value = workbench_n57_a_label_message_name_v
}

workbench_n57_a_label_message_name_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n57_submit : EventBinding {
    event = Submit
    action = workbenchRun
    arguments = [workbench_n57_x_scenario]
    concurrency = Exclusive
}

workbench_n57_x_scenario : Argument {
    parameter = "scenario"
    form = Binding
    value = workbench_n57_x_scenario_v
}

workbench_n57_x_scenario_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n57_children : SlotFill {
    slot = "children"
    content = [workbench_n58]
}

workbench_n58 : Body {
    form = Call
    call = workbench_n58_call
}

workbench_n58_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n58_a_id, workbench_n58_a_variant, workbench_n58_a_label]
    slots = [workbench_n58_children]
}

workbench_n58_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n58_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "quiet"
}

workbench_n58_a_label : Argument {
    parameter = "label"
    form = Message
    message = workbench_n58_a_label_message
}

workbench_n58_a_label_message : Message {
    key = "runLabel"
    arguments = [workbench_n58_a_label_message_name]
}

workbench_n58_a_label_message_name : Argument {
    parameter = "name"
    form = Binding
    value = workbench_n58_a_label_message_name_v
}

workbench_n58_a_label_message_name_v : Binding {
    expression = "scenario.name"
    dependencies = ["scenario.name"]
}

workbench_n58_children : SlotFill {
    slot = "children"
    content = [workbench_n58_text]
}

workbench_n58_text : Body {
    form = TextRuns
    runs = workbench_n58_runs
}

workbench_n58_runs : TextRuns {
    runs = [workbench_n58_r0]
}

workbench_n58_r0 : Run {
    form = Literal
    literal = "Run"
}

workbench_n59 : Body {
    form = Call
    call = workbench_n59_call
}

workbench_n59_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n59_a_id, workbench_n59_a_label]
    slots = [workbench_n59_children]
    as = "plan"
    events = [workbench_n59_submit]
}

workbench_n59_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "plan"
}

workbench_n59_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Plan"
}

workbench_n59_submit : EventBinding {
    event = Submit
    action = workbenchPlan
    arguments = [workbench_n59_x_args]
    concurrency = Exclusive
}

workbench_n59_x_args : Argument {
    parameter = "args"
    form = Binding
    value = workbench_n59_x_args_v
}

workbench_n59_x_args_v : Binding {
    expression = "plan.draft"
    dependencies = ["plan.draft"]
}

workbench_n59_children : SlotFill {
    slot = "children"
    content = [workbench_n60, workbench_n63, workbench_n67, workbench_n72, workbench_n73, workbench_n74]
}

workbench_n60 : Body {
    form = Call
    call = workbench_n60_call
}

workbench_n60_call : Call {
    component = ui::kit::kitChoice
    arguments = [workbench_n60_a_id, workbench_n60_a_name, workbench_n60_a_label, workbench_n60_a_closedSet]
    slots = [workbench_n60_children]
}

workbench_n60_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "priority"
}

workbench_n60_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "priority"
}

workbench_n60_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Priority"
}

workbench_n60_a_closedSet : Argument {
    parameter = "closedSet"
    form = Literal
    literal = "WorkbenchPriority"
}

workbench_n60_children : SlotFill {
    slot = "children"
    content = [workbench_n61, workbench_n62]
}

workbench_n61 : Body {
    form = Call
    call = workbench_n61_call
}

workbench_n61_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n61_a_id, workbench_n61_a_value]
    slots = [workbench_n61_children]
}

workbench_n61_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "low"
}

workbench_n61_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Low"
}

workbench_n61_children : SlotFill {
    slot = "children"
    content = [workbench_n61_text]
}

workbench_n61_text : Body {
    form = TextRuns
    runs = workbench_n61_runs
}

workbench_n61_runs : TextRuns {
    runs = [workbench_n61_r0]
}

workbench_n61_r0 : Run {
    form = Literal
    literal = "Low"
}

workbench_n62 : Body {
    form = Call
    call = workbench_n62_call
}

workbench_n62_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n62_a_id, workbench_n62_a_value]
    slots = [workbench_n62_children]
}

workbench_n62_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "high"
}

workbench_n62_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "High"
}

workbench_n62_children : SlotFill {
    slot = "children"
    content = [workbench_n62_text]
}

workbench_n62_text : Body {
    form = TextRuns
    runs = workbench_n62_runs
}

workbench_n62_runs : TextRuns {
    runs = [workbench_n62_r0]
}

workbench_n62_r0 : Run {
    form = Literal
    literal = "High"
}

workbench_n63 : Body {
    form = Call
    call = workbench_n63_call
}

workbench_n63_call : Call {
    component = ui::kit::kitListField
    arguments = [workbench_n63_a_id, workbench_n63_a_name, workbench_n63_a_label]
    slots = [workbench_n63_children]
}

workbench_n63_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "levels"
}

workbench_n63_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "levels"
}

workbench_n63_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Levels"
}

workbench_n63_children : SlotFill {
    slot = "children"
    content = [workbench_n64]
}

workbench_n64 : Body {
    form = Call
    call = workbench_n64_call
}

workbench_n64_call : Call {
    component = ui::kit::kitChoice
    arguments = [workbench_n64_a_id, workbench_n64_a_name, workbench_n64_a_label, workbench_n64_a_closedSet]
    slots = [workbench_n64_children]
}

workbench_n64_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "level"
}

workbench_n64_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "item"
}

workbench_n64_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Level"
}

workbench_n64_a_closedSet : Argument {
    parameter = "closedSet"
    form = Literal
    literal = "WorkbenchPriority"
}

workbench_n64_children : SlotFill {
    slot = "children"
    content = [workbench_n65, workbench_n66]
}

workbench_n65 : Body {
    form = Call
    call = workbench_n65_call
}

workbench_n65_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n65_a_id, workbench_n65_a_value]
    slots = [workbench_n65_children]
}

workbench_n65_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "low"
}

workbench_n65_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Low"
}

workbench_n65_children : SlotFill {
    slot = "children"
    content = [workbench_n65_text]
}

workbench_n65_text : Body {
    form = TextRuns
    runs = workbench_n65_runs
}

workbench_n65_runs : TextRuns {
    runs = [workbench_n65_r0]
}

workbench_n65_r0 : Run {
    form = Literal
    literal = "Low"
}

workbench_n66 : Body {
    form = Call
    call = workbench_n66_call
}

workbench_n66_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n66_a_id, workbench_n66_a_value]
    slots = [workbench_n66_children]
}

workbench_n66_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "high"
}

workbench_n66_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "High"
}

workbench_n66_children : SlotFill {
    slot = "children"
    content = [workbench_n66_text]
}

workbench_n66_text : Body {
    form = TextRuns
    runs = workbench_n66_runs
}

workbench_n66_runs : TextRuns {
    runs = [workbench_n66_r0]
}

workbench_n66_r0 : Run {
    form = Literal
    literal = "High"
}

workbench_n67 : Body {
    form = Call
    call = workbench_n67_call
}

workbench_n67_call : Call {
    component = ui::kit::kitMapField
    arguments = [workbench_n67_a_id, workbench_n67_a_name, workbench_n67_a_label]
    slots = [workbench_n67_children]
}

workbench_n67_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rates"
}

workbench_n67_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "rates"
}

workbench_n67_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Rates"
}

workbench_n67_children : SlotFill {
    slot = "children"
    content = [workbench_n68, workbench_n71]
}

workbench_n68 : Body {
    form = Call
    call = workbench_n68_call
}

workbench_n68_call : Call {
    component = ui::kit::kitChoice
    arguments = [workbench_n68_a_id, workbench_n68_a_name, workbench_n68_a_label, workbench_n68_a_closedSet]
    slots = [workbench_n68_children]
}

workbench_n68_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "key"
}

workbench_n68_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "key"
}

workbench_n68_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Priority of the rate"
}

workbench_n68_a_closedSet : Argument {
    parameter = "closedSet"
    form = Literal
    literal = "WorkbenchPriority"
}

workbench_n68_children : SlotFill {
    slot = "children"
    content = [workbench_n69, workbench_n70]
}

workbench_n69 : Body {
    form = Call
    call = workbench_n69_call
}

workbench_n69_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n69_a_id, workbench_n69_a_value]
    slots = [workbench_n69_children]
}

workbench_n69_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "low"
}

workbench_n69_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Low"
}

workbench_n69_children : SlotFill {
    slot = "children"
    content = [workbench_n69_text]
}

workbench_n69_text : Body {
    form = TextRuns
    runs = workbench_n69_runs
}

workbench_n69_runs : TextRuns {
    runs = [workbench_n69_r0]
}

workbench_n69_r0 : Run {
    form = Literal
    literal = "Low"
}

workbench_n70 : Body {
    form = Call
    call = workbench_n70_call
}

workbench_n70_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n70_a_id, workbench_n70_a_value]
    slots = [workbench_n70_children]
}

workbench_n70_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "high"
}

workbench_n70_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "High"
}

workbench_n70_children : SlotFill {
    slot = "children"
    content = [workbench_n70_text]
}

workbench_n70_text : Body {
    form = TextRuns
    runs = workbench_n70_runs
}

workbench_n70_runs : TextRuns {
    runs = [workbench_n70_r0]
}

workbench_n70_r0 : Run {
    form = Literal
    literal = "High"
}

workbench_n71 : Body {
    form = Call
    call = workbench_n71_call
}

workbench_n71_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [workbench_n71_a_id, workbench_n71_a_name, workbench_n71_a_label]
    slots = [workbench_n71_children]
}

workbench_n71_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

workbench_n71_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "value"
}

workbench_n71_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Rate"
}

workbench_n71_children : SlotFill {
    slot = "children"
    content = [workbench_n71_text]
}

workbench_n71_text : Body {
    form = TextRuns
    runs = workbench_n71_runs
}

workbench_n71_runs : TextRuns {
    runs = [workbench_n71_r0]
}

workbench_n71_r0 : Run {
    form = Literal
    literal = "A natural number"
}

workbench_n72 : Body {
    form = Call
    call = workbench_n72_call
}

workbench_n72_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n72_a_id, workbench_n72_a_variant]
    slots = [workbench_n72_children]
}

workbench_n72_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n72_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

workbench_n72_children : SlotFill {
    slot = "children"
    content = [workbench_n72_text]
}

workbench_n72_text : Body {
    form = TextRuns
    runs = workbench_n72_runs
}

workbench_n72_runs : TextRuns {
    runs = [workbench_n72_r0]
}

workbench_n72_r0 : Run {
    form = Literal
    literal = "Plan"
}

workbench_n73 : Body {
    form = Call
    call = workbench_n73_call
}

workbench_n73_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n73_a_id]
    slots = [workbench_n73_children]
}

workbench_n73_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "planned"
}

workbench_n73_children : SlotFill {
    slot = "children"
    content = [workbench_n73_text]
}

workbench_n73_text : Body {
    form = TextRuns
    runs = workbench_n73_runs
}

workbench_n73_runs : TextRuns {
    runs = [workbench_n73_r0]
}

workbench_n73_r0 : Run {
    form = Binding
    binding = workbench_n73_r0_v
}

workbench_n73_r0_v : Binding {
    expression = "plan.answer.priority"
    dependencies = ["plan.answer.priority"]
}

workbench_n74 : Body {
    form = Call
    call = workbench_n74_call
}

workbench_n74_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n74_a_id]
    slots = [workbench_n74_children]
}

workbench_n74_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

workbench_n74_children : SlotFill {
    slot = "children"
    content = [workbench_n74_text]
}

workbench_n74_text : Body {
    form = TextRuns
    runs = workbench_n74_runs
}

workbench_n74_runs : TextRuns {
    runs = [workbench_n74_r0]
}

workbench_n74_r0 : Run {
    form = Binding
    binding = workbench_n74_r0_v
}

workbench_n74_r0_v : Binding {
    expression = "plan.error"
    dependencies = ["plan.error"]
}

workbench_n75 : Body {
    form = Query
    query = workbench_n75_query
}

workbench_n75_query : Query {
    source = workbenchParams
    as = "params"
    body = workbench_n76
}

workbench_n76 : Body {
    form = Call
    call = workbench_n76_call
}

workbench_n76_call : Call {
    component = ui::kit::kitForm
    arguments = [workbench_n76_a_id, workbench_n76_a_label]
    slots = [workbench_n76_children]
    as = "fire"
    events = [workbench_n76_submit]
}

workbench_n76_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fire"
}

workbench_n76_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Fire"
}

workbench_n76_submit : EventBinding {
    event = Submit
    action = workbenchFire
    arguments = [workbench_n76_x_args]
    concurrency = Exclusive
}

workbench_n76_x_args : Argument {
    parameter = "args"
    form = Binding
    value = workbench_n76_x_args_v
}

workbench_n76_x_args_v : Binding {
    expression = "fire.draft"
    dependencies = ["fire.draft"]
}

workbench_n76_children : SlotFill {
    slot = "children"
    content = [workbench_n77, workbench_n81, workbench_n82, workbench_n83]
}

workbench_n77 : Body {
    form = Repeat
    repeat = workbench_n77_repeat
}

workbench_n77_repeat : Repeat {
    collection = workbench_n77_of
    item = "param"
    key = workbench_n78_key
    body = workbench_n78
}

workbench_n77_of : Binding {
    expression = "params.data"
    resultType = "List"
    dependencies = ["params.data"]
}

workbench_n78_key : Binding {
    expression = "param.name"
    dependencies = ["param.name"]
}

workbench_n78 : Body {
    form = Call
    call = workbench_n78_call
}

workbench_n78_call : Call {
    component = ui::kit::kitChoice
    arguments = [workbench_n78_a_id, workbench_n78_a_name, workbench_n78_a_label, workbench_n78_a_closedSet]
    slots = [workbench_n78_children]
}

workbench_n78_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "param"
}

workbench_n78_a_name : Argument {
    parameter = "name"
    form = Binding
    value = workbench_n78_a_name_v
}

workbench_n78_a_name_v : Binding {
    expression = "param.name"
    dependencies = ["param.name"]
}

workbench_n78_a_label : Argument {
    parameter = "label"
    form = Binding
    value = workbench_n78_a_label_v
}

workbench_n78_a_label_v : Binding {
    expression = "param.name"
    dependencies = ["param.name"]
}

workbench_n78_a_closedSet : Argument {
    parameter = "closedSet"
    form = Binding
    value = workbench_n78_a_closedSet_v
}

workbench_n78_a_closedSet_v : Binding {
    expression = "param.typeName"
    dependencies = ["param.typeName"]
}

workbench_n78_children : SlotFill {
    slot = "children"
    content = [workbench_n79]
}

workbench_n79 : Body {
    form = Repeat
    repeat = workbench_n79_repeat
}

workbench_n79_repeat : Repeat {
    collection = workbench_n79_of
    item = "member"
    key = workbench_n80_key
    body = workbench_n80
}

workbench_n79_of : Binding {
    expression = "param.members"
    resultType = "List"
    dependencies = ["param.members"]
}

workbench_n80_key : Binding {
    expression = "member"
    dependencies = ["member"]
}

workbench_n80 : Body {
    form = Call
    call = workbench_n80_call
}

workbench_n80_call : Call {
    component = ui::kit::kitOption
    arguments = [workbench_n80_a_id, workbench_n80_a_value]
    slots = [workbench_n80_children]
}

workbench_n80_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "option"
}

workbench_n80_a_value : Argument {
    parameter = "value"
    form = Binding
    value = workbench_n80_a_value_v
}

workbench_n80_a_value_v : Binding {
    expression = "member"
    dependencies = ["member"]
}

workbench_n80_children : SlotFill {
    slot = "children"
    content = [workbench_n80_text]
}

workbench_n80_text : Body {
    form = TextRuns
    runs = workbench_n80_runs
}

workbench_n80_runs : TextRuns {
    runs = [workbench_n80_r0]
}

workbench_n80_r0 : Run {
    form = Binding
    binding = workbench_n80_r0_v
}

workbench_n80_r0_v : Binding {
    expression = "member"
    dependencies = ["member"]
}

workbench_n81 : Body {
    form = Call
    call = workbench_n81_call
}

workbench_n81_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [workbench_n81_a_id, workbench_n81_a_variant]
    slots = [workbench_n81_children]
}

workbench_n81_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

workbench_n81_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

workbench_n81_children : SlotFill {
    slot = "children"
    content = [workbench_n81_text]
}

workbench_n81_text : Body {
    form = TextRuns
    runs = workbench_n81_runs
}

workbench_n81_runs : TextRuns {
    runs = [workbench_n81_r0]
}

workbench_n81_r0 : Run {
    form = Literal
    literal = "Fire"
}

workbench_n82 : Body {
    form = Call
    call = workbench_n82_call
}

workbench_n82_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n82_a_id]
    slots = [workbench_n82_children]
}

workbench_n82_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fired"
}

workbench_n82_children : SlotFill {
    slot = "children"
    content = [workbench_n82_text]
}

workbench_n82_text : Body {
    form = TextRuns
    runs = workbench_n82_runs
}

workbench_n82_runs : TextRuns {
    runs = [workbench_n82_r0]
}

workbench_n82_r0 : Run {
    form = Binding
    binding = workbench_n82_r0_v
}

workbench_n82_r0_v : Binding {
    expression = "fire.answer.inputs"
    dependencies = ["fire.answer.inputs"]
}

workbench_n83 : Body {
    form = Call
    call = workbench_n83_call
}

workbench_n83_call : Call {
    component = ui::kit::kitParagraph
    arguments = [workbench_n83_a_id]
    slots = [workbench_n83_children]
}

workbench_n83_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

workbench_n83_children : SlotFill {
    slot = "children"
    content = [workbench_n83_text]
}

workbench_n83_text : Body {
    form = TextRuns
    runs = workbench_n83_runs
}

workbench_n83_runs : TextRuns {
    runs = [workbench_n83_r0]
}

workbench_n83_r0 : Run {
    form = Binding
    binding = workbench_n83_r0_v
}

workbench_n83_r0_v : Binding {
    expression = "fire.error"
    dependencies = ["fire.error"]
}
