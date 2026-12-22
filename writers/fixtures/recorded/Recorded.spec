spec 0.1

package recorded

use ui::{Argument, Binding, Body, Call, Choose, Component, EventBinding, MessageText, Query, Repeat, Run, SlotFill, TextRuns}

# The parcels of an invented harbour, each with its note, and a form that closes the day; the page shows the answers recorded with it, says which note was not recorded, and shows the times it measured of itself.
recorded : Component {
    symbol = "Recorded"
    body = recorded_n0
}

recorded_n0 : Body {
    form = Call
    call = recorded_n0_call
}

recorded_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [recorded_n0_a_id]
    slots = [recorded_n0_children]
}

recorded_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "recorded"
}

recorded_n0_children : SlotFill {
    slot = "children"
    content = [recorded_n1, recorded_n2, recorded_n13, recorded_n17]
}

recorded_n1 : Body {
    form = Call
    call = recorded_n1_call
}

recorded_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [recorded_n1_a_id]
    slots = [recorded_n1_children]
}

recorded_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

recorded_n1_children : SlotFill {
    slot = "children"
    content = [recorded_n1_text]
}

recorded_n1_text : Body {
    form = TextRuns
    runs = recorded_n1_runs
}

recorded_n1_runs : TextRuns {
    runs = [recorded_n1_r0]
}

recorded_n1_r0 : Run {
    form = Literal
    literal = "Parcels"
}

recorded_n2 : Body {
    form = Query
    query = recorded_n2_query
}

recorded_n2_query : Query {
    source = parcelList
    as = "parcels"
    body = recorded_n3
}

recorded_n3 : Body {
    form = Call
    call = recorded_n3_call
}

recorded_n3_call : Call {
    component = ui::kit::kitCollection
    arguments = [recorded_n3_a_id, recorded_n3_a_label]
    slots = [recorded_n3_children]
}

recorded_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcels"
}

recorded_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Parcels"
}

recorded_n3_children : SlotFill {
    slot = "children"
    content = [recorded_n4]
}

recorded_n4 : Body {
    form = Repeat
    repeat = recorded_n4_repeat
}

recorded_n4_repeat : Repeat {
    collection = recorded_n4_of
    item = "parcel"
    key = recorded_key_f
    body = recorded_n5
}

recorded_n4_of : Binding {
    expression = "parcels.data"
    resultType = "List"
    dependencies = ["parcels.data"]
}

recorded_key_f : Binding {
    expression = "parcel.id"
    dependencies = ["parcel.id"]
}

recorded_n5 : Body {
    form = Call
    call = recorded_n5_call
}

recorded_n5_call : Call {
    component = ui::kit::kitStack
    arguments = [recorded_n5_a_id]
    slots = [recorded_n5_children]
}

recorded_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcel"
}

recorded_n5_children : SlotFill {
    slot = "children"
    content = [recorded_n6, recorded_n7]
}

recorded_n6 : Body {
    form = Call
    call = recorded_n6_call
}

recorded_n6_call : Call {
    component = ui::kit::kitParagraph
    arguments = [recorded_n6_a_id]
    slots = [recorded_n6_children]
}

recorded_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "to"
}

recorded_n6_children : SlotFill {
    slot = "children"
    content = [recorded_n6_text]
}

recorded_n6_text : Body {
    form = TextRuns
    runs = recorded_n6_runs
}

recorded_n6_runs : TextRuns {
    runs = [recorded_n6_r0, recorded_n6_r1, recorded_n6_r2]
}

recorded_n6_r0 : Run {
    form = Binding
    binding = recorded_n6_r0_v
}

recorded_n6_r0_v : Binding {
    expression = "parcel.id"
    dependencies = ["parcel.id"]
}

recorded_n6_r1 : Run {
    form = Literal
    literal = " to "
}

recorded_n6_r2 : Run {
    form = Binding
    binding = recorded_n6_r2_v
}

recorded_n6_r2_v : Binding {
    expression = "parcel.to"
    dependencies = ["parcel.to"]
}

recorded_n7 : Body {
    form = Query
    query = recorded_n7_query
}

recorded_n7_query : Query {
    source = parcelNote
    arguments = [recorded_n7_a_id]
    as = "note"
    body = recorded_n8
    messages = [recorded_n7_httpMessage, recorded_n7_httpTextMessage, recorded_n7_httpEmptyMessage, recorded_n7_networkMessage, recorded_n7_answerMessage, recorded_n7_inputMessage]
}

recorded_n7_a_id : Argument {
    parameter = "id"
    form = Binding
    value = recorded_n7_a_id_v
}

recorded_n7_a_id_v : Binding {
    expression = "parcel.id"
    dependencies = ["parcel.id"]
}

recorded_n7_httpMessage : MessageText {
    code = "http"
    text = recorded_n7_httpMessage_text
}

recorded_n7_httpMessage_text : TextRuns {
    runs = [recorded_n7_httpMessage_text_r0]
}

recorded_n7_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

recorded_n7_httpTextMessage : MessageText {
    code = "httpText"
    text = recorded_n7_httpTextMessage_text
}

recorded_n7_httpTextMessage_text : TextRuns {
    runs = [recorded_n7_httpTextMessage_text_r0]
}

recorded_n7_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

recorded_n7_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = recorded_n7_httpEmptyMessage_text
}

recorded_n7_httpEmptyMessage_text : TextRuns {
    runs = [recorded_n7_httpEmptyMessage_text_r0]
}

recorded_n7_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

recorded_n7_networkMessage : MessageText {
    code = "network"
    text = recorded_n7_networkMessage_text
}

recorded_n7_networkMessage_text : TextRuns {
    runs = [recorded_n7_networkMessage_text_r0]
}

recorded_n7_networkMessage_text_r0 : Run {
    form = Literal
    literal = "{reason}"
}

recorded_n7_answerMessage : MessageText {
    code = "answer"
    text = recorded_n7_answerMessage_text
}

recorded_n7_answerMessage_text : TextRuns {
    runs = [recorded_n7_answerMessage_text_r0]
}

recorded_n7_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

recorded_n7_inputMessage : MessageText {
    code = "input"
    text = recorded_n7_inputMessage_text
}

recorded_n7_inputMessage_text : TextRuns {
    runs = [recorded_n7_inputMessage_text_r0]
}

recorded_n7_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

recorded_n8 : Body {
    form = Call
    call = recorded_n8_call
}

recorded_n8_call : Call {
    component = ui::kit::kitStack
    arguments = [recorded_n8_a_id]
    slots = [recorded_n8_children]
}

recorded_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "about"
}

recorded_n8_children : SlotFill {
    slot = "children"
    content = [recorded_n9, recorded_n11]
}

recorded_n9 : Body {
    form = Choose
    choose = recorded_n9_choose
}

recorded_n9_choose : Choose {
    predicate = recorded_n9_test
    thenBody = recorded_n10
}

recorded_n9_test : Binding {
    expression = "note.phase == Ready"
    resultType = "Bool"
    dependencies = ["note.phase"]
}

recorded_n10 : Body {
    form = Call
    call = recorded_n10_call
}

recorded_n10_call : Call {
    component = ui::kit::kitParagraph
    arguments = [recorded_n10_a_id]
    slots = [recorded_n10_children]
}

recorded_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

recorded_n10_children : SlotFill {
    slot = "children"
    content = [recorded_n10_text]
}

recorded_n10_text : Body {
    form = TextRuns
    runs = recorded_n10_runs
}

recorded_n10_runs : TextRuns {
    runs = [recorded_n10_r0]
}

recorded_n10_r0 : Run {
    form = Binding
    binding = recorded_n10_r0_v
}

recorded_n10_r0_v : Binding {
    expression = "note.data.text"
    dependencies = ["note.data.text"]
}

recorded_n11 : Body {
    form = Choose
    choose = recorded_n11_choose
}

recorded_n11_choose : Choose {
    predicate = recorded_n11_test
    thenBody = recorded_n12
}

recorded_n11_test : Binding {
    expression = "note.phase == Failed"
    resultType = "Bool"
    dependencies = ["note.phase"]
}

recorded_n12 : Body {
    form = Call
    call = recorded_n12_call
}

recorded_n12_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [recorded_n12_a_id]
    slots = [recorded_n12_children]
}

recorded_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "missing"
}

recorded_n12_children : SlotFill {
    slot = "children"
    content = [recorded_n12_text]
}

recorded_n12_text : Body {
    form = TextRuns
    runs = recorded_n12_runs
}

recorded_n12_runs : TextRuns {
    runs = [recorded_n12_r0]
}

recorded_n12_r0 : Run {
    form = Binding
    binding = recorded_n12_r0_v
}

recorded_n12_r0_v : Binding {
    expression = "note.error"
    dependencies = ["note.error"]
}

recorded_n13 : Body {
    form = Call
    call = recorded_n13_call
}

recorded_n13_call : Call {
    component = ui::kit::kitForm
    arguments = [recorded_n13_a_id, recorded_n13_a_label]
    slots = [recorded_n13_children]
    as = "close"
    events = [recorded_n13_submit]
}

recorded_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "close"
}

recorded_n13_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Close the day"
}

recorded_n13_submit : EventBinding {
    event = Submit
    action = parcelClose
    concurrency = Exclusive
}

recorded_n13_children : SlotFill {
    slot = "children"
    content = [recorded_n14, recorded_n15]
}

recorded_n14 : Body {
    form = Call
    call = recorded_n14_call
}

recorded_n14_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [recorded_n14_a_id, recorded_n14_a_variant]
    slots = [recorded_n14_children]
}

recorded_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "go"
}

recorded_n14_a_variant : Argument {
    parameter = "variant"
    form = Literal
    literal = "secondary"
}

recorded_n14_children : SlotFill {
    slot = "children"
    content = [recorded_n14_text]
}

recorded_n14_text : Body {
    form = TextRuns
    runs = recorded_n14_runs
}

recorded_n14_runs : TextRuns {
    runs = [recorded_n14_r0]
}

recorded_n14_r0 : Run {
    form = Literal
    literal = "Close the day"
}

recorded_n15 : Body {
    form = Choose
    choose = recorded_n15_choose
}

recorded_n15_choose : Choose {
    predicate = recorded_n15_test
    thenBody = recorded_n16
}

recorded_n15_test : Binding {
    expression = "close.phase == Failed"
    resultType = "Bool"
    dependencies = ["close.phase"]
}

recorded_n16 : Body {
    form = Call
    call = recorded_n16_call
}

recorded_n16_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [recorded_n16_a_id]
    slots = [recorded_n16_children]
}

recorded_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refused"
}

recorded_n16_children : SlotFill {
    slot = "children"
    content = [recorded_n16_text]
}

recorded_n16_text : Body {
    form = TextRuns
    runs = recorded_n16_runs
}

recorded_n16_runs : TextRuns {
    runs = [recorded_n16_r0]
}

recorded_n16_r0 : Run {
    form = Binding
    binding = recorded_n16_r0_v
}

recorded_n16_r0_v : Binding {
    expression = "close.error"
    dependencies = ["close.error"]
}

recorded_n17 : Body {
    form = Query
    query = recorded_n17_query
}

recorded_n17_query : Query {
    source = pageTimes
    as = "times"
    body = recorded_n18
}

recorded_n18 : Body {
    form = Call
    call = recorded_n18_call
}

recorded_n18_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [recorded_n18_a_id]
    slots = [recorded_n18_children]
}

recorded_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "times"
}

recorded_n18_children : SlotFill {
    slot = "children"
    content = [recorded_n19, recorded_n23, recorded_n27, recorded_n31]
}

recorded_n19 : Body {
    form = Call
    call = recorded_n19_call
}

recorded_n19_call : Call {
    component = ui::kit::kitKpi
    arguments = [recorded_n19_a_id]
    slots = [recorded_n19_children]
}

recorded_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

recorded_n19_children : SlotFill {
    slot = "children"
    content = [recorded_n20, recorded_n21, recorded_n22]
}

recorded_n20 : Body {
    form = Call
    call = recorded_n20_call
}

recorded_n20_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [recorded_n20_a_id]
    slots = [recorded_n20_children]
}

recorded_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

recorded_n20_children : SlotFill {
    slot = "children"
    content = [recorded_n20_text]
}

recorded_n20_text : Body {
    form = TextRuns
    runs = recorded_n20_runs
}

recorded_n20_runs : TextRuns {
    runs = [recorded_n20_r0]
}

recorded_n20_r0 : Run {
    form = Binding
    binding = recorded_n20_r0_v
}

recorded_n20_r0_v : Binding {
    expression = "times.data.load"
    dependencies = ["times.data.load"]
}

recorded_n21 : Body {
    form = Call
    call = recorded_n21_call
}

recorded_n21_call : Call {
    component = ui::kit::kitKpiUnit
    arguments = [recorded_n21_a_id]
    slots = [recorded_n21_children]
}

recorded_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unit"
}

recorded_n21_children : SlotFill {
    slot = "children"
    content = [recorded_n21_text]
}

recorded_n21_text : Body {
    form = TextRuns
    runs = recorded_n21_runs
}

recorded_n21_runs : TextRuns {
    runs = [recorded_n21_r0]
}

recorded_n21_r0 : Run {
    form = Literal
    literal = "ms"
}

recorded_n22 : Body {
    form = Call
    call = recorded_n22_call
}

recorded_n22_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [recorded_n22_a_id]
    slots = [recorded_n22_children]
}

recorded_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

recorded_n22_children : SlotFill {
    slot = "children"
    content = [recorded_n22_text]
}

recorded_n22_text : Body {
    form = TextRuns
    runs = recorded_n22_runs
}

recorded_n22_runs : TextRuns {
    runs = [recorded_n22_r0]
}

recorded_n22_r0 : Run {
    form = Literal
    literal = "Load"
}

recorded_n23 : Body {
    form = Call
    call = recorded_n23_call
}

recorded_n23_call : Call {
    component = ui::kit::kitKpi
    arguments = [recorded_n23_a_id]
    slots = [recorded_n23_children]
}

recorded_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "first"
}

recorded_n23_children : SlotFill {
    slot = "children"
    content = [recorded_n24, recorded_n25, recorded_n26]
}

recorded_n24 : Body {
    form = Call
    call = recorded_n24_call
}

recorded_n24_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [recorded_n24_a_id]
    slots = [recorded_n24_children]
}

recorded_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

recorded_n24_children : SlotFill {
    slot = "children"
    content = [recorded_n24_text]
}

recorded_n24_text : Body {
    form = TextRuns
    runs = recorded_n24_runs
}

recorded_n24_runs : TextRuns {
    runs = [recorded_n24_r0]
}

recorded_n24_r0 : Run {
    form = Binding
    binding = recorded_n24_r0_v
}

recorded_n24_r0_v : Binding {
    expression = "times.data.firstRender"
    dependencies = ["times.data.firstRender"]
}

recorded_n25 : Body {
    form = Call
    call = recorded_n25_call
}

recorded_n25_call : Call {
    component = ui::kit::kitKpiUnit
    arguments = [recorded_n25_a_id]
    slots = [recorded_n25_children]
}

recorded_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unit"
}

recorded_n25_children : SlotFill {
    slot = "children"
    content = [recorded_n25_text]
}

recorded_n25_text : Body {
    form = TextRuns
    runs = recorded_n25_runs
}

recorded_n25_runs : TextRuns {
    runs = [recorded_n25_r0]
}

recorded_n25_r0 : Run {
    form = Literal
    literal = "ms"
}

recorded_n26 : Body {
    form = Call
    call = recorded_n26_call
}

recorded_n26_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [recorded_n26_a_id]
    slots = [recorded_n26_children]
}

recorded_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

recorded_n26_children : SlotFill {
    slot = "children"
    content = [recorded_n26_text]
}

recorded_n26_text : Body {
    form = TextRuns
    runs = recorded_n26_runs
}

recorded_n26_runs : TextRuns {
    runs = [recorded_n26_r0]
}

recorded_n26_r0 : Run {
    form = Literal
    literal = "First render"
}

recorded_n27 : Body {
    form = Call
    call = recorded_n27_call
}

recorded_n27_call : Call {
    component = ui::kit::kitKpi
    arguments = [recorded_n27_a_id]
    slots = [recorded_n27_children]
}

recorded_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "last"
}

recorded_n27_children : SlotFill {
    slot = "children"
    content = [recorded_n28, recorded_n29, recorded_n30]
}

recorded_n28 : Body {
    form = Call
    call = recorded_n28_call
}

recorded_n28_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [recorded_n28_a_id]
    slots = [recorded_n28_children]
}

recorded_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

recorded_n28_children : SlotFill {
    slot = "children"
    content = [recorded_n28_text]
}

recorded_n28_text : Body {
    form = TextRuns
    runs = recorded_n28_runs
}

recorded_n28_runs : TextRuns {
    runs = [recorded_n28_r0]
}

recorded_n28_r0 : Run {
    form = Binding
    binding = recorded_n28_r0_v
}

recorded_n28_r0_v : Binding {
    expression = "times.data.lastRender"
    dependencies = ["times.data.lastRender"]
}

recorded_n29 : Body {
    form = Call
    call = recorded_n29_call
}

recorded_n29_call : Call {
    component = ui::kit::kitKpiUnit
    arguments = [recorded_n29_a_id]
    slots = [recorded_n29_children]
}

recorded_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unit"
}

recorded_n29_children : SlotFill {
    slot = "children"
    content = [recorded_n29_text]
}

recorded_n29_text : Body {
    form = TextRuns
    runs = recorded_n29_runs
}

recorded_n29_runs : TextRuns {
    runs = [recorded_n29_r0]
}

recorded_n29_r0 : Run {
    form = Literal
    literal = "ms"
}

recorded_n30 : Body {
    form = Call
    call = recorded_n30_call
}

recorded_n30_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [recorded_n30_a_id]
    slots = [recorded_n30_children]
}

recorded_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

recorded_n30_children : SlotFill {
    slot = "children"
    content = [recorded_n30_text]
}

recorded_n30_text : Body {
    form = TextRuns
    runs = recorded_n30_runs
}

recorded_n30_runs : TextRuns {
    runs = [recorded_n30_r0]
}

recorded_n30_r0 : Run {
    form = Literal
    literal = "Last render"
}

recorded_n31 : Body {
    form = Call
    call = recorded_n31_call
}

recorded_n31_call : Call {
    component = ui::kit::kitKpi
    arguments = [recorded_n31_a_id]
    slots = [recorded_n31_children]
}

recorded_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "renders"
}

recorded_n31_children : SlotFill {
    slot = "children"
    content = [recorded_n32, recorded_n33]
}

recorded_n32 : Body {
    form = Call
    call = recorded_n32_call
}

recorded_n32_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [recorded_n32_a_id]
    slots = [recorded_n32_children]
}

recorded_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

recorded_n32_children : SlotFill {
    slot = "children"
    content = [recorded_n32_text]
}

recorded_n32_text : Body {
    form = TextRuns
    runs = recorded_n32_runs
}

recorded_n32_runs : TextRuns {
    runs = [recorded_n32_r0]
}

recorded_n32_r0 : Run {
    form = Binding
    binding = recorded_n32_r0_v
}

recorded_n32_r0_v : Binding {
    expression = "times.data.renders"
    dependencies = ["times.data.renders"]
}

recorded_n33 : Body {
    form = Call
    call = recorded_n33_call
}

recorded_n33_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [recorded_n33_a_id]
    slots = [recorded_n33_children]
}

recorded_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

recorded_n33_children : SlotFill {
    slot = "children"
    content = [recorded_n33_text]
}

recorded_n33_text : Body {
    form = TextRuns
    runs = recorded_n33_runs
}

recorded_n33_runs : TextRuns {
    runs = [recorded_n33_r0]
}

recorded_n33_r0 : Run {
    form = Literal
    literal = "Renders"
}
