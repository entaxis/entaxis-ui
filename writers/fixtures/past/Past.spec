spec 0.1

package past

use ui::{Argument, Binding, Body, Call, Component, MessageText, Parameter, Query, Run, SlotFill, TextRuns}

# Figures with their past behind them; six known when the page is built, one of them without a point, and one that the page reads from its service.
past : Component {
    symbol = "Past"
    parameters = [past_p_report]
    body = past_n0
}

past_p_report : Parameter {
    name = "report"
    valueType = "shop::Report"
}

past_n0 : Body {
    form = Call
    call = past_n0_call
}

past_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [past_n0_a_id]
    slots = [past_n0_children]
}

past_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "past"
}

past_n0_children : SlotFill {
    slot = "children"
    content = [past_n1, past_n28]
}

past_n1 : Body {
    form = Call
    call = past_n1_call
}

past_n1_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [past_n1_a_id]
    slots = [past_n1_children]
}

past_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "known"
}

past_n1_children : SlotFill {
    slot = "children"
    content = [past_n2, past_n7, past_n11, past_n15, past_n19, past_n24]
}

past_n2 : Body {
    form = Call
    call = past_n2_call
}

past_n2_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n2_a_id]
    slots = [past_n2_children]
}

past_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

past_n2_children : SlotFill {
    slot = "children"
    content = [past_n3, past_n4, past_n5, past_n6]
}

past_n3 : Body {
    form = Call
    call = past_n3_call
}

past_n3_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n3_a_id]
    slots = [past_n3_children]
}

past_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n3_children : SlotFill {
    slot = "children"
    content = [past_n3_text]
}

past_n3_text : Body {
    form = TextRuns
    runs = past_n3_runs
}

past_n3_runs : TextRuns {
    runs = [past_n3_r0]
}

past_n3_r0 : Run {
    form = Literal
    literal = "412"
}

past_n4 : Body {
    form = Call
    call = past_n4_call
}

past_n4_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n4_a_id]
    slots = [past_n4_children]
}

past_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n4_children : SlotFill {
    slot = "children"
    content = [past_n4_text]
}

past_n4_text : Body {
    form = TextRuns
    runs = past_n4_runs
}

past_n4_runs : TextRuns {
    runs = [past_n4_r0]
}

past_n4_r0 : Run {
    form = Literal
    literal = "Requests a day"
}

past_n5 : Body {
    form = Call
    call = past_n5_call
}

past_n5_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [past_n5_a_id, past_n5_a_tone]
    slots = [past_n5_children]
}

past_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trend"
}

past_n5_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

past_n5_children : SlotFill {
    slot = "children"
    content = [past_n5_text]
}

past_n5_text : Body {
    form = TextRuns
    runs = past_n5_runs
}

past_n5_runs : TextRuns {
    runs = [past_n5_r0]
}

past_n5_r0 : Run {
    form = Literal
    literal = "up 12 percent"
}

past_n6 : Body {
    form = Call
    call = past_n6_call
}

past_n6_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n6_a_id, past_n6_a_points]
}

past_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n6_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n6_a_points_v
}

past_n6_a_points_v : Binding {
    expression = "report.loads"
    dependencies = ["report.loads"]
}

past_n7 : Body {
    form = Call
    call = past_n7_call
}

past_n7_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n7_a_id]
    slots = [past_n7_children]
}

past_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gaps"
}

past_n7_children : SlotFill {
    slot = "children"
    content = [past_n8, past_n9, past_n10]
}

past_n8 : Body {
    form = Call
    call = past_n8_call
}

past_n8_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n8_a_id]
    slots = [past_n8_children]
}

past_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n8_children : SlotFill {
    slot = "children"
    content = [past_n8_text]
}

past_n8_text : Body {
    form = TextRuns
    runs = past_n8_runs
}

past_n8_runs : TextRuns {
    runs = [past_n8_r0]
}

past_n8_r0 : Run {
    form = Literal
    literal = "96"
}

past_n9 : Body {
    form = Call
    call = past_n9_call
}

past_n9_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n9_a_id]
    slots = [past_n9_children]
}

past_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n9_children : SlotFill {
    slot = "children"
    content = [past_n9_text]
}

past_n9_text : Body {
    form = TextRuns
    runs = past_n9_runs
}

past_n9_runs : TextRuns {
    runs = [past_n9_r0]
}

past_n9_r0 : Run {
    form = Literal
    literal = "Requests with a gap"
}

past_n10 : Body {
    form = Call
    call = past_n10_call
}

past_n10_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n10_a_id, past_n10_a_points]
}

past_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n10_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n10_a_points_v
}

past_n10_a_points_v : Binding {
    expression = "report.gaps"
    dependencies = ["report.gaps"]
}

past_n11 : Body {
    form = Call
    call = past_n11_call
}

past_n11_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n11_a_id]
    slots = [past_n11_children]
}

past_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "single"
}

past_n11_children : SlotFill {
    slot = "children"
    content = [past_n12, past_n13, past_n14]
}

past_n12 : Body {
    form = Call
    call = past_n12_call
}

past_n12_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n12_a_id]
    slots = [past_n12_children]
}

past_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n12_children : SlotFill {
    slot = "children"
    content = [past_n12_text]
}

past_n12_text : Body {
    form = TextRuns
    runs = past_n12_runs
}

past_n12_runs : TextRuns {
    runs = [past_n12_r0]
}

past_n12_r0 : Run {
    form = Literal
    literal = "7"
}

past_n13 : Body {
    form = Call
    call = past_n13_call
}

past_n13_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n13_a_id]
    slots = [past_n13_children]
}

past_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n13_children : SlotFill {
    slot = "children"
    content = [past_n13_text]
}

past_n13_text : Body {
    form = TextRuns
    runs = past_n13_runs
}

past_n13_runs : TextRuns {
    runs = [past_n13_r0]
}

past_n13_r0 : Run {
    form = Literal
    literal = "Measured once"
}

past_n14 : Body {
    form = Call
    call = past_n14_call
}

past_n14_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n14_a_id, past_n14_a_points]
}

past_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n14_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n14_a_points_v
}

past_n14_a_points_v : Binding {
    expression = "report.single"
    dependencies = ["report.single"]
}

past_n15 : Body {
    form = Call
    call = past_n15_call
}

past_n15_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n15_a_id]
    slots = [past_n15_children]
}

past_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "level"
}

past_n15_children : SlotFill {
    slot = "children"
    content = [past_n16, past_n17, past_n18]
}

past_n16 : Body {
    form = Call
    call = past_n16_call
}

past_n16_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n16_a_id]
    slots = [past_n16_children]
}

past_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n16_children : SlotFill {
    slot = "children"
    content = [past_n16_text]
}

past_n16_text : Body {
    form = TextRuns
    runs = past_n16_runs
}

past_n16_runs : TextRuns {
    runs = [past_n16_r0]
}

past_n16_r0 : Run {
    form = Literal
    literal = "5"
}

past_n17 : Body {
    form = Call
    call = past_n17_call
}

past_n17_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n17_a_id]
    slots = [past_n17_children]
}

past_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n17_children : SlotFill {
    slot = "children"
    content = [past_n17_text]
}

past_n17_text : Body {
    form = TextRuns
    runs = past_n17_runs
}

past_n17_runs : TextRuns {
    runs = [past_n17_r0]
}

past_n17_r0 : Run {
    form = Literal
    literal = "Always the same"
}

past_n18 : Body {
    form = Call
    call = past_n18_call
}

past_n18_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n18_a_id, past_n18_a_points]
}

past_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n18_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n18_a_points_v
}

past_n18_a_points_v : Binding {
    expression = "report.level"
    dependencies = ["report.level"]
}

past_n19 : Body {
    form = Call
    call = past_n19_call
}

past_n19_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n19_a_id]
    slots = [past_n19_children]
}

past_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "balance"
}

past_n19_children : SlotFill {
    slot = "children"
    content = [past_n20, past_n21, past_n22, past_n23]
}

past_n20 : Body {
    form = Call
    call = past_n20_call
}

past_n20_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n20_a_id]
    slots = [past_n20_children]
}

past_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n20_children : SlotFill {
    slot = "children"
    content = [past_n20_text]
}

past_n20_text : Body {
    form = TextRuns
    runs = past_n20_runs
}

past_n20_runs : TextRuns {
    runs = [past_n20_r0]
}

past_n20_r0 : Run {
    form = Literal
    literal = "-3.5"
}

past_n21 : Body {
    form = Call
    call = past_n21_call
}

past_n21_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n21_a_id]
    slots = [past_n21_children]
}

past_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n21_children : SlotFill {
    slot = "children"
    content = [past_n21_text]
}

past_n21_text : Body {
    form = TextRuns
    runs = past_n21_runs
}

past_n21_runs : TextRuns {
    runs = [past_n21_r0]
}

past_n21_r0 : Run {
    form = Literal
    literal = "Balance"
}

past_n22 : Body {
    form = Call
    call = past_n22_call
}

past_n22_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [past_n22_a_id, past_n22_a_tone]
    slots = [past_n22_children]
}

past_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trend"
}

past_n22_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "error"
}

past_n22_children : SlotFill {
    slot = "children"
    content = [past_n22_text]
}

past_n22_text : Body {
    form = TextRuns
    runs = past_n22_runs
}

past_n22_runs : TextRuns {
    runs = [past_n22_r0]
}

past_n22_r0 : Run {
    form = Literal
    literal = "below 0"
}

past_n23 : Body {
    form = Call
    call = past_n23_call
}

past_n23_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n23_a_id, past_n23_a_points, past_n23_a_pastMessage]
}

past_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n23_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n23_a_points_v
}

past_n23_a_points_v : Binding {
    expression = "report.balance"
    dependencies = ["report.balance"]
}

past_n23_a_pastMessage : Argument {
    parameter = "pastMessage"
    form = Literal
    literal = "Von {first} bis {last}, zwischen {lowest} und {highest}"
}

past_n24 : Body {
    form = Call
    call = past_n24_call
}

past_n24_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n24_a_id]
    slots = [past_n24_children]
}

past_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "none"
}

past_n24_children : SlotFill {
    slot = "children"
    content = [past_n25, past_n26, past_n27]
}

past_n25 : Body {
    form = Call
    call = past_n25_call
}

past_n25_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n25_a_id]
    slots = [past_n25_children]
}

past_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n25_children : SlotFill {
    slot = "children"
    content = [past_n25_text]
}

past_n25_text : Body {
    form = TextRuns
    runs = past_n25_runs
}

past_n25_runs : TextRuns {
    runs = [past_n25_r0]
}

past_n25_r0 : Run {
    form = Literal
    literal = "0"
}

past_n26 : Body {
    form = Call
    call = past_n26_call
}

past_n26_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n26_a_id]
    slots = [past_n26_children]
}

past_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n26_children : SlotFill {
    slot = "children"
    content = [past_n26_text]
}

past_n26_text : Body {
    form = TextRuns
    runs = past_n26_runs
}

past_n26_runs : TextRuns {
    runs = [past_n26_r0]
}

past_n26_r0 : Run {
    form = Literal
    literal = "Without a past"
}

past_n27 : Body {
    form = Call
    call = past_n27_call
}

past_n27_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n27_a_id, past_n27_a_points]
}

past_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n27_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n27_a_points_v
}

past_n27_a_points_v : Binding {
    expression = "report.none"
    dependencies = ["report.none"]
}

past_n28 : Body {
    form = Query
    query = past_n28_query
}

past_n28_query : Query {
    source = visitPast
    as = "visits"
    body = past_n29
    messages = [past_n28_httpMessage, past_n28_httpTextMessage, past_n28_httpEmptyMessage, past_n28_networkMessage, past_n28_answerMessage, past_n28_inputMessage]
}

past_n28_httpMessage : MessageText {
    code = "http"
    text = past_n28_httpMessage_text
}

past_n28_httpMessage_text : TextRuns {
    runs = [past_n28_httpMessage_text_r0]
}

past_n28_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

past_n28_httpTextMessage : MessageText {
    code = "httpText"
    text = past_n28_httpTextMessage_text
}

past_n28_httpTextMessage_text : TextRuns {
    runs = [past_n28_httpTextMessage_text_r0]
}

past_n28_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

past_n28_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = past_n28_httpEmptyMessage_text
}

past_n28_httpEmptyMessage_text : TextRuns {
    runs = [past_n28_httpEmptyMessage_text_r0]
}

past_n28_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

past_n28_networkMessage : MessageText {
    code = "network"
    text = past_n28_networkMessage_text
}

past_n28_networkMessage_text : TextRuns {
    runs = [past_n28_networkMessage_text_r0]
}

past_n28_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

past_n28_answerMessage : MessageText {
    code = "answer"
    text = past_n28_answerMessage_text
}

past_n28_answerMessage_text : TextRuns {
    runs = [past_n28_answerMessage_text_r0]
}

past_n28_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

past_n28_inputMessage : MessageText {
    code = "input"
    text = past_n28_inputMessage_text
}

past_n28_inputMessage_text : TextRuns {
    runs = [past_n28_inputMessage_text_r0]
}

past_n28_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

past_n29 : Body {
    form = Call
    call = past_n29_call
}

past_n29_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [past_n29_a_id]
    slots = [past_n29_children]
}

past_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

past_n29_children : SlotFill {
    slot = "children"
    content = [past_n30]
}

past_n30 : Body {
    form = Call
    call = past_n30_call
}

past_n30_call : Call {
    component = ui::kit::kitKpi
    arguments = [past_n30_a_id]
    slots = [past_n30_children]
}

past_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "visits"
}

past_n30_children : SlotFill {
    slot = "children"
    content = [past_n31, past_n32, past_n33]
}

past_n31 : Body {
    form = Call
    call = past_n31_call
}

past_n31_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [past_n31_a_id]
    slots = [past_n31_children]
}

past_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

past_n31_children : SlotFill {
    slot = "children"
    content = [past_n31_text]
}

past_n31_text : Body {
    form = TextRuns
    runs = past_n31_runs
}

past_n31_runs : TextRuns {
    runs = [past_n31_r0]
}

past_n31_r0 : Run {
    form = Binding
    binding = past_n31_r0_v
}

past_n31_r0_v : Binding {
    expression = "visits.data.now"
    dependencies = ["visits.data.now"]
}

past_n32 : Body {
    form = Call
    call = past_n32_call
}

past_n32_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [past_n32_a_id]
    slots = [past_n32_children]
}

past_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

past_n32_children : SlotFill {
    slot = "children"
    content = [past_n32_text]
}

past_n32_text : Body {
    form = TextRuns
    runs = past_n32_runs
}

past_n32_runs : TextRuns {
    runs = [past_n32_r0]
}

past_n32_r0 : Run {
    form = Literal
    literal = "Visits"
}

past_n33 : Body {
    form = Call
    call = past_n33_call
}

past_n33_call : Call {
    component = ui::kit::kitKpiLine
    arguments = [past_n33_a_id, past_n33_a_points]
}

past_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

past_n33_a_points : Argument {
    parameter = "points"
    form = Binding
    value = past_n33_a_points_v
}

past_n33_a_points_v : Binding {
    expression = "visits.data.past"
    dependencies = ["visits.data.past"]
}
