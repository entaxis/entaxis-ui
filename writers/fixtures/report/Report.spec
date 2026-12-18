spec 0.1

package report

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The report of a nightly run, its landmarks a banner with its title and a set of sections, its main content and a footer; headings of levels 1 to 6; a meter with its low and high part and best value and one without them; the errors by kind as ranked bars known when the page is built; and the slowest jobs as ranked bars the page reads from the run's API.
report : Component {
    symbol = "Report"
    parameters = [report_p_title]
    body = report_n0
}

report_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

report_n0 : Body {
    form = Call
    call = report_n0_call
}

report_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [report_n0_a_id]
    slots = [report_n0_children]
}

report_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "report"
}

report_n0_children : SlotFill {
    slot = "children"
    content = [report_n1, report_n5, report_n22]
}

report_n1 : Body {
    form = Call
    call = report_n1_call
}

report_n1_call : Call {
    component = ui::kit::kitPageHeader
    arguments = [report_n1_a_id]
    slots = [report_n1_children]
}

report_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "top"
}

report_n1_children : SlotFill {
    slot = "children"
    content = [report_n2, report_n3]
}

report_n2 : Body {
    form = Call
    call = report_n2_call
}

report_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [report_n2_a_id]
    slots = [report_n2_children]
}

report_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

report_n2_children : SlotFill {
    slot = "children"
    content = [report_n2_text]
}

report_n2_text : Body {
    form = TextRuns
    runs = report_n2_runs
}

report_n2_runs : TextRuns {
    runs = [report_n2_r0]
}

report_n2_r0 : Run {
    form = Binding
    binding = report_n2_r0_v
}

report_n2_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

report_n3 : Body {
    form = Call
    call = report_n3_call
}

report_n3_call : Call {
    component = ui::kit::kitPageNav
    arguments = [report_n3_a_id, report_n3_a_label]
    slots = [report_n3_children]
}

report_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "sections"
}

report_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Sections"
}

report_n3_children : SlotFill {
    slot = "children"
    content = [report_n4]
}

report_n4 : Body {
    form = Call
    call = report_n4_call
}

report_n4_call : Call {
    component = ui::kit::kitParagraph
    arguments = [report_n4_a_id]
    slots = [report_n4_children]
}

report_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "list"
}

report_n4_children : SlotFill {
    slot = "children"
    content = [report_n4_text]
}

report_n4_text : Body {
    form = TextRuns
    runs = report_n4_runs
}

report_n4_runs : TextRuns {
    runs = [report_n4_r0]
}

report_n4_r0 : Run {
    form = Literal
    literal = "Checks, time, errors and jobs"
}

report_n5 : Body {
    form = Call
    call = report_n5_call
}

report_n5_call : Call {
    component = ui::kit::kitPageMain
    arguments = [report_n5_a_id]
    slots = [report_n5_children]
}

report_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

report_n5_children : SlotFill {
    slot = "children"
    content = [report_n6, report_n7, report_n8, report_n9, report_n10, report_n11, report_n15, report_n16, report_n20, report_n21]
}

report_n6 : Body {
    form = Call
    call = report_n6_call
}

report_n6_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [report_n6_a_id, report_n6_a_level]
    slots = [report_n6_children]
}

report_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "checks"
}

report_n6_a_level : Argument {
    parameter = "level"
    form = Binding
    value = report_n6_a_level_v
}

report_n6_a_level_v : Binding {
    expression = "2"
}

report_n6_children : SlotFill {
    slot = "children"
    content = [report_n6_text]
}

report_n6_text : Body {
    form = TextRuns
    runs = report_n6_runs
}

report_n6_runs : TextRuns {
    runs = [report_n6_r0]
}

report_n6_r0 : Run {
    form = Literal
    literal = "Checks"
}

report_n7 : Body {
    form = Call
    call = report_n7_call
}

report_n7_call : Call {
    component = ui::kit::kitMeter
    arguments = [report_n7_a_id, report_n7_a_label, report_n7_a_value, report_n7_a_min, report_n7_a_max, report_n7_a_low, report_n7_a_high, report_n7_a_optimum]
    slots = [report_n7_children]
}

report_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "passed"
}

report_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Checks passed"
}

report_n7_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n7_a_value_v
}

report_n7_a_value_v : Binding {
    expression = "46"
}

report_n7_a_min : Argument {
    parameter = "min"
    form = Binding
    value = report_n7_a_min_v
}

report_n7_a_min_v : Binding {
    expression = "0"
}

report_n7_a_max : Argument {
    parameter = "max"
    form = Binding
    value = report_n7_a_max_v
}

report_n7_a_max_v : Binding {
    expression = "50"
}

report_n7_a_low : Argument {
    parameter = "low"
    form = Binding
    value = report_n7_a_low_v
}

report_n7_a_low_v : Binding {
    expression = "40"
}

report_n7_a_high : Argument {
    parameter = "high"
    form = Binding
    value = report_n7_a_high_v
}

report_n7_a_high_v : Binding {
    expression = "48"
}

report_n7_a_optimum : Argument {
    parameter = "optimum"
    form = Binding
    value = report_n7_a_optimum_v
}

report_n7_a_optimum_v : Binding {
    expression = "50"
}

report_n7_children : SlotFill {
    slot = "children"
    content = [report_n7_text]
}

report_n7_text : Body {
    form = TextRuns
    runs = report_n7_runs
}

report_n7_runs : TextRuns {
    runs = [report_n7_r0]
}

report_n7_r0 : Run {
    form = Literal
    literal = "46 of 50"
}

report_n8 : Body {
    form = Call
    call = report_n8_call
}

report_n8_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [report_n8_a_id, report_n8_a_level]
    slots = [report_n8_children]
}

report_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "time"
}

report_n8_a_level : Argument {
    parameter = "level"
    form = Binding
    value = report_n8_a_level_v
}

report_n8_a_level_v : Binding {
    expression = "3"
}

report_n8_children : SlotFill {
    slot = "children"
    content = [report_n8_text]
}

report_n8_text : Body {
    form = TextRuns
    runs = report_n8_runs
}

report_n8_runs : TextRuns {
    runs = [report_n8_r0]
}

report_n8_r0 : Run {
    form = Literal
    literal = "Time"
}

report_n9 : Body {
    form = Call
    call = report_n9_call
}

report_n9_call : Call {
    component = ui::kit::kitMeter
    arguments = [report_n9_a_id, report_n9_a_label, report_n9_a_value, report_n9_a_min, report_n9_a_max]
    slots = [report_n9_children]
}

report_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "minutes"
}

report_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Minutes of the budget"
}

report_n9_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n9_a_value_v
}

report_n9_a_value_v : Binding {
    expression = "34"
}

report_n9_a_min : Argument {
    parameter = "min"
    form = Binding
    value = report_n9_a_min_v
}

report_n9_a_min_v : Binding {
    expression = "0"
}

report_n9_a_max : Argument {
    parameter = "max"
    form = Binding
    value = report_n9_a_max_v
}

report_n9_a_max_v : Binding {
    expression = "60"
}

report_n9_children : SlotFill {
    slot = "children"
    content = [report_n9_text]
}

report_n9_text : Body {
    form = TextRuns
    runs = report_n9_runs
}

report_n9_runs : TextRuns {
    runs = [report_n9_r0]
}

report_n9_r0 : Run {
    form = Literal
    literal = "34 of 60 minutes"
}

report_n10 : Body {
    form = Call
    call = report_n10_call
}

report_n10_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [report_n10_a_id, report_n10_a_level]
    slots = [report_n10_children]
}

report_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "errors"
}

report_n10_a_level : Argument {
    parameter = "level"
    form = Binding
    value = report_n10_a_level_v
}

report_n10_a_level_v : Binding {
    expression = "4"
}

report_n10_children : SlotFill {
    slot = "children"
    content = [report_n10_text]
}

report_n10_text : Body {
    form = TextRuns
    runs = report_n10_runs
}

report_n10_runs : TextRuns {
    runs = [report_n10_r0]
}

report_n10_r0 : Run {
    form = Literal
    literal = "Errors"
}

report_n11 : Body {
    form = Call
    call = report_n11_call
}

report_n11_call : Call {
    component = ui::kit::kitRankedBars
    arguments = [report_n11_a_id, report_n11_a_label]
    slots = [report_n11_children]
}

report_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "kinds"
}

report_n11_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Errors by kind"
}

report_n11_children : SlotFill {
    slot = "children"
    content = [report_n12, report_n13, report_n14]
}

report_n12 : Body {
    form = Call
    call = report_n12_call
}

report_n12_call : Call {
    component = ui::kit::kitRankedBar
    arguments = [report_n12_a_id, report_n12_a_value]
    slots = [report_n12_children]
}

report_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "timeout"
}

report_n12_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n12_a_value_v
}

report_n12_a_value_v : Binding {
    expression = "42"
}

report_n12_children : SlotFill {
    slot = "children"
    content = [report_n12_text]
}

report_n12_text : Body {
    form = TextRuns
    runs = report_n12_runs
}

report_n12_runs : TextRuns {
    runs = [report_n12_r0]
}

report_n12_r0 : Run {
    form = Literal
    literal = "Timeout"
}

report_n13 : Body {
    form = Call
    call = report_n13_call
}

report_n13_call : Call {
    component = ui::kit::kitRankedBar
    arguments = [report_n13_a_id, report_n13_a_value]
    slots = [report_n13_children]
}

report_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refused"
}

report_n13_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n13_a_value_v
}

report_n13_a_value_v : Binding {
    expression = "21"
}

report_n13_children : SlotFill {
    slot = "children"
    content = [report_n13_text]
}

report_n13_text : Body {
    form = TextRuns
    runs = report_n13_runs
}

report_n13_runs : TextRuns {
    runs = [report_n13_r0]
}

report_n13_r0 : Run {
    form = Literal
    literal = "Refused"
}

report_n14 : Body {
    form = Call
    call = report_n14_call
}

report_n14_call : Call {
    component = ui::kit::kitRankedBar
    arguments = [report_n14_a_id, report_n14_a_value]
    slots = [report_n14_children]
}

report_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parse"
}

report_n14_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n14_a_value_v
}

report_n14_a_value_v : Binding {
    expression = "0"
}

report_n14_children : SlotFill {
    slot = "children"
    content = [report_n14_text]
}

report_n14_text : Body {
    form = TextRuns
    runs = report_n14_runs
}

report_n14_runs : TextRuns {
    runs = [report_n14_r0]
}

report_n14_r0 : Run {
    form = Literal
    literal = "Parse"
}

report_n15 : Body {
    form = Call
    call = report_n15_call
}

report_n15_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [report_n15_a_id, report_n15_a_level]
    slots = [report_n15_children]
}

report_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "jobs"
}

report_n15_a_level : Argument {
    parameter = "level"
    form = Binding
    value = report_n15_a_level_v
}

report_n15_a_level_v : Binding {
    expression = "5"
}

report_n15_children : SlotFill {
    slot = "children"
    content = [report_n15_text]
}

report_n15_text : Body {
    form = TextRuns
    runs = report_n15_runs
}

report_n15_runs : TextRuns {
    runs = [report_n15_r0]
}

report_n15_r0 : Run {
    form = Literal
    literal = "Jobs"
}

report_n16 : Body {
    form = Query
    query = report_n16_query
}

report_n16_query : Query {
    source = reportJobs
    as = "run"
    body = report_n17
}

report_n17 : Body {
    form = Call
    call = report_n17_call
}

report_n17_call : Call {
    component = ui::kit::kitRankedBars
    arguments = [report_n17_a_id, report_n17_a_label]
    slots = [report_n17_children]
}

report_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "slowest"
}

report_n17_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Slowest jobs"
}

report_n17_children : SlotFill {
    slot = "children"
    content = [report_n18]
}

report_n18 : Body {
    form = Repeat
    repeat = report_n18_repeat
}

report_n18_repeat : Repeat {
    collection = report_n18_of
    item = "job"
    key = report_n19_key
    body = report_n19
}

report_n18_of : Binding {
    expression = "run.data"
    resultType = "List"
    dependencies = ["run.data"]
}

report_n19_key : Binding {
    expression = "job.name"
    dependencies = ["job.name"]
}

report_n19 : Body {
    form = Call
    call = report_n19_call
}

report_n19_call : Call {
    component = ui::kit::kitRankedBar
    arguments = [report_n19_a_id, report_n19_a_value]
    slots = [report_n19_children]
}

report_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "job"
}

report_n19_a_value : Argument {
    parameter = "value"
    form = Binding
    value = report_n19_a_value_v
}

report_n19_a_value_v : Binding {
    expression = "job.seconds"
    dependencies = ["job.seconds"]
}

report_n19_children : SlotFill {
    slot = "children"
    content = [report_n19_text]
}

report_n19_text : Body {
    form = TextRuns
    runs = report_n19_runs
}

report_n19_runs : TextRuns {
    runs = [report_n19_r0]
}

report_n19_r0 : Run {
    form = Binding
    binding = report_n19_r0_v
}

report_n19_r0_v : Binding {
    expression = "job.name"
    dependencies = ["job.name"]
}

report_n20 : Body {
    form = Call
    call = report_n20_call
}

report_n20_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [report_n20_a_id, report_n20_a_level]
    slots = [report_n20_children]
}

report_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "notes"
}

report_n20_a_level : Argument {
    parameter = "level"
    form = Binding
    value = report_n20_a_level_v
}

report_n20_a_level_v : Binding {
    expression = "6"
}

report_n20_children : SlotFill {
    slot = "children"
    content = [report_n20_text]
}

report_n20_text : Body {
    form = TextRuns
    runs = report_n20_runs
}

report_n20_runs : TextRuns {
    runs = [report_n20_r0]
}

report_n20_r0 : Run {
    form = Literal
    literal = "Notes"
}

report_n21 : Body {
    form = Call
    call = report_n21_call
}

report_n21_call : Call {
    component = ui::kit::kitParagraph
    arguments = [report_n21_a_id]
    slots = [report_n21_children]
}

report_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

report_n21_children : SlotFill {
    slot = "children"
    content = [report_n21_text]
}

report_n21_text : Body {
    form = TextRuns
    runs = report_n21_runs
}

report_n21_runs : TextRuns {
    runs = [report_n21_r0]
}

report_n21_r0 : Run {
    form = Literal
    literal = "Times are in seconds."
}

report_n22 : Body {
    form = Call
    call = report_n22_call
}

report_n22_call : Call {
    component = ui::kit::kitPageFooter
    arguments = [report_n22_a_id]
    slots = [report_n22_children]
}

report_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "end"
}

report_n22_children : SlotFill {
    slot = "children"
    content = [report_n23]
}

report_n23 : Body {
    form = Call
    call = report_n23_call
}

report_n23_call : Call {
    component = ui::kit::kitParagraph
    arguments = [report_n23_a_id]
    slots = [report_n23_children]
}

report_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "made"
}

report_n23_children : SlotFill {
    slot = "children"
    content = [report_n23_text]
}

report_n23_text : Body {
    form = TextRuns
    runs = report_n23_runs
}

report_n23_runs : TextRuns {
    runs = [report_n23_r0]
}

report_n23_r0 : Run {
    form = Literal
    literal = "Written by the nightly run"
}
