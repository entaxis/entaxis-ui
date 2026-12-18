spec 0.1

package figures

use ui::{Argument, Binding, Body, Call, Component, Parameter, Run, SlotFill, TextRuns}

# A report's key figures and its badges, one of each tone; the figures give a number, a unit, a label and a trend, the last without a unit or a trend.
figures : Component {
    symbol = "Figures"
    parameters = [figures_p_period]
    body = figures_n0
}

figures_p_period : Parameter {
    name = "period"
    valueType = "Text"
    default = "This week"
}

figures_n0 : Body {
    form = Call
    call = figures_n0_call
}

figures_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [figures_n0_a_id]
    slots = [figures_n0_children]
}

figures_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "figures"
}

figures_n0_children : SlotFill {
    slot = "children"
    content = [figures_n1, figures_n2, figures_n3, figures_n20]
}

figures_n1 : Body {
    form = Call
    call = figures_n1_call
}

figures_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [figures_n1_a_id]
    slots = [figures_n1_children]
}

figures_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

figures_n1_children : SlotFill {
    slot = "children"
    content = [figures_n1_text]
}

figures_n1_text : Body {
    form = TextRuns
    runs = figures_n1_runs
}

figures_n1_runs : TextRuns {
    runs = [figures_n1_r0]
}

figures_n1_r0 : Run {
    form = Literal
    literal = "Figures"
}

figures_n2 : Body {
    form = Call
    call = figures_n2_call
}

figures_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [figures_n2_a_id]
    slots = [figures_n2_children]
}

figures_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "period"
}

figures_n2_children : SlotFill {
    slot = "children"
    content = [figures_n2_text]
}

figures_n2_text : Body {
    form = TextRuns
    runs = figures_n2_runs
}

figures_n2_runs : TextRuns {
    runs = [figures_n2_r0]
}

figures_n2_r0 : Run {
    form = Binding
    binding = figures_n2_r0_v
}

figures_n2_r0_v : Binding {
    expression = "period"
    dependencies = ["period"]
}

figures_n3 : Body {
    form = Call
    call = figures_n3_call
}

figures_n3_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [figures_n3_a_id]
    slots = [figures_n3_children]
}

figures_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "kpis"
}

figures_n3_children : SlotFill {
    slot = "children"
    content = [figures_n4, figures_n8, figures_n13, figures_n17]
}

figures_n4 : Body {
    form = Call
    call = figures_n4_call
}

figures_n4_call : Call {
    component = ui::kit::kitKpi
    arguments = [figures_n4_a_id]
    slots = [figures_n4_children]
}

figures_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "requests"
}

figures_n4_children : SlotFill {
    slot = "children"
    content = [figures_n5, figures_n6, figures_n7]
}

figures_n5 : Body {
    form = Call
    call = figures_n5_call
}

figures_n5_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [figures_n5_a_id]
    slots = [figures_n5_children]
}

figures_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

figures_n5_children : SlotFill {
    slot = "children"
    content = [figures_n5_text]
}

figures_n5_text : Body {
    form = TextRuns
    runs = figures_n5_runs
}

figures_n5_runs : TextRuns {
    runs = [figures_n5_r0]
}

figures_n5_r0 : Run {
    form = Literal
    literal = "1204"
}

figures_n6 : Body {
    form = Call
    call = figures_n6_call
}

figures_n6_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [figures_n6_a_id]
    slots = [figures_n6_children]
}

figures_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

figures_n6_children : SlotFill {
    slot = "children"
    content = [figures_n6_text]
}

figures_n6_text : Body {
    form = TextRuns
    runs = figures_n6_runs
}

figures_n6_runs : TextRuns {
    runs = [figures_n6_r0]
}

figures_n6_r0 : Run {
    form = Literal
    literal = "Requests"
}

figures_n7 : Body {
    form = Call
    call = figures_n7_call
}

figures_n7_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [figures_n7_a_id, figures_n7_a_tone]
    slots = [figures_n7_children]
}

figures_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trend"
}

figures_n7_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

figures_n7_children : SlotFill {
    slot = "children"
    content = [figures_n7_text]
}

figures_n7_text : Body {
    form = TextRuns
    runs = figures_n7_runs
}

figures_n7_runs : TextRuns {
    runs = [figures_n7_r0]
}

figures_n7_r0 : Run {
    form = Literal
    literal = "up 4 percent"
}

figures_n8 : Body {
    form = Call
    call = figures_n8_call
}

figures_n8_call : Call {
    component = ui::kit::kitKpi
    arguments = [figures_n8_a_id]
    slots = [figures_n8_children]
}

figures_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "latency"
}

figures_n8_children : SlotFill {
    slot = "children"
    content = [figures_n9, figures_n10, figures_n11, figures_n12]
}

figures_n9 : Body {
    form = Call
    call = figures_n9_call
}

figures_n9_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [figures_n9_a_id]
    slots = [figures_n9_children]
}

figures_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

figures_n9_children : SlotFill {
    slot = "children"
    content = [figures_n9_text]
}

figures_n9_text : Body {
    form = TextRuns
    runs = figures_n9_runs
}

figures_n9_runs : TextRuns {
    runs = [figures_n9_r0]
}

figures_n9_r0 : Run {
    form = Literal
    literal = "42"
}

figures_n10 : Body {
    form = Call
    call = figures_n10_call
}

figures_n10_call : Call {
    component = ui::kit::kitKpiUnit
    arguments = [figures_n10_a_id]
    slots = [figures_n10_children]
}

figures_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unit"
}

figures_n10_children : SlotFill {
    slot = "children"
    content = [figures_n10_text]
}

figures_n10_text : Body {
    form = TextRuns
    runs = figures_n10_runs
}

figures_n10_runs : TextRuns {
    runs = [figures_n10_r0]
}

figures_n10_r0 : Run {
    form = Literal
    literal = "ms"
}

figures_n11 : Body {
    form = Call
    call = figures_n11_call
}

figures_n11_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [figures_n11_a_id]
    slots = [figures_n11_children]
}

figures_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

figures_n11_children : SlotFill {
    slot = "children"
    content = [figures_n11_text]
}

figures_n11_text : Body {
    form = TextRuns
    runs = figures_n11_runs
}

figures_n11_runs : TextRuns {
    runs = [figures_n11_r0]
}

figures_n11_r0 : Run {
    form = Literal
    literal = "Median latency"
}

figures_n12 : Body {
    form = Call
    call = figures_n12_call
}

figures_n12_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [figures_n12_a_id, figures_n12_a_tone]
    slots = [figures_n12_children]
}

figures_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trend"
}

figures_n12_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "warn"
}

figures_n12_children : SlotFill {
    slot = "children"
    content = [figures_n12_text]
}

figures_n12_text : Body {
    form = TextRuns
    runs = figures_n12_runs
}

figures_n12_runs : TextRuns {
    runs = [figures_n12_r0]
}

figures_n12_r0 : Run {
    form = Literal
    literal = "up 8 ms"
}

figures_n13 : Body {
    form = Call
    call = figures_n13_call
}

figures_n13_call : Call {
    component = ui::kit::kitKpi
    arguments = [figures_n13_a_id]
    slots = [figures_n13_children]
}

figures_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "errors"
}

figures_n13_children : SlotFill {
    slot = "children"
    content = [figures_n14, figures_n15, figures_n16]
}

figures_n14 : Body {
    form = Call
    call = figures_n14_call
}

figures_n14_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [figures_n14_a_id]
    slots = [figures_n14_children]
}

figures_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

figures_n14_children : SlotFill {
    slot = "children"
    content = [figures_n14_text]
}

figures_n14_text : Body {
    form = TextRuns
    runs = figures_n14_runs
}

figures_n14_runs : TextRuns {
    runs = [figures_n14_r0]
}

figures_n14_r0 : Run {
    form = Literal
    literal = "3"
}

figures_n15 : Body {
    form = Call
    call = figures_n15_call
}

figures_n15_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [figures_n15_a_id]
    slots = [figures_n15_children]
}

figures_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

figures_n15_children : SlotFill {
    slot = "children"
    content = [figures_n15_text]
}

figures_n15_text : Body {
    form = TextRuns
    runs = figures_n15_runs
}

figures_n15_runs : TextRuns {
    runs = [figures_n15_r0]
}

figures_n15_r0 : Run {
    form = Literal
    literal = "Errors"
}

figures_n16 : Body {
    form = Call
    call = figures_n16_call
}

figures_n16_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [figures_n16_a_id, figures_n16_a_tone]
    slots = [figures_n16_children]
}

figures_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trend"
}

figures_n16_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "error"
}

figures_n16_children : SlotFill {
    slot = "children"
    content = [figures_n16_text]
}

figures_n16_text : Body {
    form = TextRuns
    runs = figures_n16_runs
}

figures_n16_runs : TextRuns {
    runs = [figures_n16_r0]
}

figures_n16_r0 : Run {
    form = Literal
    literal = "up 2"
}

figures_n17 : Body {
    form = Call
    call = figures_n17_call
}

figures_n17_call : Call {
    component = ui::kit::kitKpi
    arguments = [figures_n17_a_id]
    slots = [figures_n17_children]
}

figures_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "users"
}

figures_n17_children : SlotFill {
    slot = "children"
    content = [figures_n18, figures_n19]
}

figures_n18 : Body {
    form = Call
    call = figures_n18_call
}

figures_n18_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [figures_n18_a_id]
    slots = [figures_n18_children]
}

figures_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

figures_n18_children : SlotFill {
    slot = "children"
    content = [figures_n18_text]
}

figures_n18_text : Body {
    form = TextRuns
    runs = figures_n18_runs
}

figures_n18_runs : TextRuns {
    runs = [figures_n18_r0]
}

figures_n18_r0 : Run {
    form = Literal
    literal = "318"
}

figures_n19 : Body {
    form = Call
    call = figures_n19_call
}

figures_n19_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [figures_n19_a_id]
    slots = [figures_n19_children]
}

figures_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

figures_n19_children : SlotFill {
    slot = "children"
    content = [figures_n19_text]
}

figures_n19_text : Body {
    form = TextRuns
    runs = figures_n19_runs
}

figures_n19_runs : TextRuns {
    runs = [figures_n19_r0]
}

figures_n19_r0 : Run {
    form = Literal
    literal = "Active users"
}

figures_n20 : Body {
    form = Call
    call = figures_n20_call
}

figures_n20_call : Call {
    component = ui::kit::kitInline
    arguments = [figures_n20_a_id]
    slots = [figures_n20_children]
}

figures_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "badges"
}

figures_n20_children : SlotFill {
    slot = "children"
    content = [figures_n21, figures_n22, figures_n23, figures_n24]
}

figures_n21 : Body {
    form = Call
    call = figures_n21_call
}

figures_n21_call : Call {
    component = ui::kit::kitBadge
    arguments = [figures_n21_a_id]
    slots = [figures_n21_children]
}

figures_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "draft"
}

figures_n21_children : SlotFill {
    slot = "children"
    content = [figures_n21_text]
}

figures_n21_text : Body {
    form = TextRuns
    runs = figures_n21_runs
}

figures_n21_runs : TextRuns {
    runs = [figures_n21_r0]
}

figures_n21_r0 : Run {
    form = Literal
    literal = "Draft"
}

figures_n22 : Body {
    form = Call
    call = figures_n22_call
}

figures_n22_call : Call {
    component = ui::kit::kitBadge
    arguments = [figures_n22_a_id, figures_n22_a_tone]
    slots = [figures_n22_children]
}

figures_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "passed"
}

figures_n22_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

figures_n22_children : SlotFill {
    slot = "children"
    content = [figures_n22_text]
}

figures_n22_text : Body {
    form = TextRuns
    runs = figures_n22_runs
}

figures_n22_runs : TextRuns {
    runs = [figures_n22_r0]
}

figures_n22_r0 : Run {
    form = Literal
    literal = "Passed"
}

figures_n23 : Body {
    form = Call
    call = figures_n23_call
}

figures_n23_call : Call {
    component = ui::kit::kitBadge
    arguments = [figures_n23_a_id, figures_n23_a_tone]
    slots = [figures_n23_children]
}

figures_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "slow"
}

figures_n23_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "warn"
}

figures_n23_children : SlotFill {
    slot = "children"
    content = [figures_n23_text]
}

figures_n23_text : Body {
    form = TextRuns
    runs = figures_n23_runs
}

figures_n23_runs : TextRuns {
    runs = [figures_n23_r0]
}

figures_n23_r0 : Run {
    form = Literal
    literal = "Slow"
}

figures_n24 : Body {
    form = Call
    call = figures_n24_call
}

figures_n24_call : Call {
    component = ui::kit::kitBadge
    arguments = [figures_n24_a_id, figures_n24_a_tone]
    slots = [figures_n24_children]
}

figures_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

figures_n24_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "error"
}

figures_n24_children : SlotFill {
    slot = "children"
    content = [figures_n24_text]
}

figures_n24_text : Body {
    form = TextRuns
    runs = figures_n24_runs
}

figures_n24_runs : TextRuns {
    runs = [figures_n24_r0]
}

figures_n24_r0 : Run {
    form = Literal
    literal = "Failed"
}
