spec 0.1

package depot

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# Parcels on their way through a depot, each with its steps as a track, and the scans of a day, each with its time, how long it took and its result; those known when the page is built, and those the page reads from its service.
depot : Component {
    symbol = "Depot"
    parameters = [depot_p_parcels, depot_p_scans]
    body = depot_n0
}

depot_p_parcels : Parameter {
    name = "parcels"
    valueType = "List<yard::Parcel>"
}

depot_p_scans : Parameter {
    name = "scans"
    valueType = "List<yard::Scan>"
}

depot_n0 : Body {
    form = Call
    call = depot_n0_call
}

depot_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [depot_n0_a_id]
    slots = [depot_n0_children]
}

depot_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "depot"
}

depot_n0_children : SlotFill {
    slot = "children"
    content = [depot_n1, depot_n2, depot_n9, depot_n16]
}

depot_n1 : Body {
    form = Call
    call = depot_n1_call
}

depot_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [depot_n1_a_id]
    slots = [depot_n1_children]
}

depot_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

depot_n1_children : SlotFill {
    slot = "children"
    content = [depot_n1_text]
}

depot_n1_text : Body {
    form = TextRuns
    runs = depot_n1_runs
}

depot_n1_runs : TextRuns {
    runs = [depot_n1_r0]
}

depot_n1_r0 : Run {
    form = Literal
    literal = "Parcels"
}

depot_n2 : Body {
    form = Call
    call = depot_n2_call
}

depot_n2_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n2_a_id, depot_n2_a_label]
    slots = [depot_n2_children]
}

depot_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "known"
}

depot_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Known parcels"
}

depot_n2_children : SlotFill {
    slot = "children"
    content = [depot_n3]
}

depot_n3 : Body {
    form = Repeat
    repeat = depot_n3_repeat
}

depot_n3_repeat : Repeat {
    collection = depot_n3_of
    item = "parcel"
    key = depot_key_e
    body = depot_n4
}

depot_n3_of : Binding {
    expression = "parcels"
    resultType = "List"
    dependencies = ["parcels"]
}

depot_key_e : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n4 : Body {
    form = Call
    call = depot_n4_call
}

depot_n4_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n4_a_id]
    slots = [depot_n4_children]
}

depot_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcel"
}

depot_n4_children : SlotFill {
    slot = "children"
    content = [depot_n5, depot_n6]
}

depot_n5 : Body {
    form = Call
    call = depot_n5_call
}

depot_n5_call : Call {
    component = ui::kit::kitLabel
    arguments = [depot_n5_a_id]
    slots = [depot_n5_children]
}

depot_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n5_children : SlotFill {
    slot = "children"
    content = [depot_n5_text]
}

depot_n5_text : Body {
    form = TextRuns
    runs = depot_n5_runs
}

depot_n5_runs : TextRuns {
    runs = [depot_n5_r0]
}

depot_n5_r0 : Run {
    form = Binding
    binding = depot_n5_r0_v
}

depot_n5_r0_v : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n6 : Body {
    form = Call
    call = depot_n6_call
}

depot_n6_call : Call {
    component = ui::kit::kitStepTrack
    arguments = [depot_n6_a_id]
    slots = [depot_n6_children]
}

depot_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "track"
}

depot_n6_children : SlotFill {
    slot = "children"
    content = [depot_n7]
}

depot_n7 : Body {
    form = Repeat
    repeat = depot_n7_repeat
}

depot_n7_repeat : Repeat {
    collection = depot_n7_of
    item = "step"
    keyBy = Index
    body = depot_n8
}

depot_n7_of : Binding {
    expression = "parcel.steps"
    resultType = "List"
    dependencies = ["parcel.steps"]
}

depot_n8 : Body {
    form = Call
    call = depot_n8_call
}

depot_n8_call : Call {
    component = ui::kit::kitStep
    arguments = [depot_n8_a_id, depot_n8_a_name, depot_n8_a_state, depot_n8_a_tones]
}

depot_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "step"
}

depot_n8_a_name : Argument {
    parameter = "name"
    form = Binding
    value = depot_n8_a_name_v
}

depot_n8_a_name_v : Binding {
    expression = "step.name"
    dependencies = ["step.name"]
}

depot_n8_a_state : Argument {
    parameter = "state"
    form = Binding
    value = depot_n8_a_state_v
}

depot_n8_a_state_v : Binding {
    expression = "step.state"
    dependencies = ["step.state"]
}

depot_n8_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"
}

depot_n9 : Body {
    form = Call
    call = depot_n9_call
}

depot_n9_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n9_a_id, depot_n9_a_label]
    slots = [depot_n9_children]
}

depot_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "log"
}

depot_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Known scans"
}

depot_n9_children : SlotFill {
    slot = "children"
    content = [depot_n10]
}

depot_n10 : Body {
    form = Repeat
    repeat = depot_n10_repeat
}

depot_n10_repeat : Repeat {
    collection = depot_n10_of
    item = "scan"
    key = depot_key_l
    body = depot_n11
}

depot_n10_of : Binding {
    expression = "scans"
    resultType = "List"
    dependencies = ["scans"]
}

depot_key_l : Binding {
    expression = "scan.number"
    dependencies = ["scan.number"]
}

depot_n11 : Body {
    form = Call
    call = depot_n11_call
}

depot_n11_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n11_a_id]
    slots = [depot_n11_children]
}

depot_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scan"
}

depot_n11_children : SlotFill {
    slot = "children"
    content = [depot_n12, depot_n13, depot_n14, depot_n15]
}

depot_n12 : Body {
    form = Call
    call = depot_n12_call
}

depot_n12_call : Call {
    component = ui::kit::kitClockTime
    arguments = [depot_n12_a_id, depot_n12_a_at]
}

depot_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "when"
}

depot_n12_a_at : Argument {
    parameter = "at"
    form = Binding
    value = depot_n12_a_at_v
}

depot_n12_a_at_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n13 : Body {
    form = Call
    call = depot_n13_call
}

depot_n13_call : Call {
    component = ui::kit::kitParagraph
    arguments = [depot_n13_a_id]
    slots = [depot_n13_children]
}

depot_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "what"
}

depot_n13_children : SlotFill {
    slot = "children"
    content = [depot_n13_text]
}

depot_n13_text : Body {
    form = TextRuns
    runs = depot_n13_runs
}

depot_n13_runs : TextRuns {
    runs = [depot_n13_r0]
}

depot_n13_r0 : Run {
    form = Binding
    binding = depot_n13_r0_v
}

depot_n13_r0_v : Binding {
    expression = "scan.what"
    dependencies = ["scan.what"]
}

depot_n14 : Body {
    form = Call
    call = depot_n14_call
}

depot_n14_call : Call {
    component = ui::kit::kitAge
    arguments = [depot_n14_a_id, depot_n14_a_since, depot_n14_a_until]
}

depot_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "age"
}

depot_n14_a_since : Argument {
    parameter = "since"
    form = Binding
    value = depot_n14_a_since_v
}

depot_n14_a_since_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n14_a_until : Argument {
    parameter = "until"
    form = Binding
    value = depot_n14_a_until_v
}

depot_n14_a_until_v : Binding {
    expression = "scan.ended"
    dependencies = ["scan.ended"]
}

depot_n15 : Body {
    form = Call
    call = depot_n15_call
}

depot_n15_call : Call {
    component = ui::kit::kitBadge
    arguments = [depot_n15_a_id, depot_n15_a_tone, depot_n15_a_tones]
    slots = [depot_n15_children]
}

depot_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n15_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = depot_n15_a_tone_v
}

depot_n15_a_tone_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}

depot_n15_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Going=info, Fine=ok, Damaged=error, *=neutral"
}

depot_n15_children : SlotFill {
    slot = "children"
    content = [depot_n15_text]
}

depot_n15_text : Body {
    form = TextRuns
    runs = depot_n15_runs
}

depot_n15_runs : TextRuns {
    runs = [depot_n15_r0]
}

depot_n15_r0 : Run {
    form = Binding
    binding = depot_n15_r0_v
}

depot_n15_r0_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}

depot_n16 : Body {
    form = Query
    query = depot_n16_query
}

depot_n16_query : Query {
    source = parcelList
    as = "live"
    body = depot_n17
}

depot_n17 : Body {
    form = Call
    call = depot_n17_call
}

depot_n17_call : Call {
    component = ui::kit::kitStack
    arguments = [depot_n17_a_id]
    slots = [depot_n17_children]
}

depot_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "today"
}

depot_n17_children : SlotFill {
    slot = "children"
    content = [depot_n18, depot_n25]
}

depot_n18 : Body {
    form = Call
    call = depot_n18_call
}

depot_n18_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n18_a_id, depot_n18_a_label]
    slots = [depot_n18_children]
}

depot_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

depot_n18_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Parcels of today"
}

depot_n18_children : SlotFill {
    slot = "children"
    content = [depot_n19]
}

depot_n19 : Body {
    form = Repeat
    repeat = depot_n19_repeat
}

depot_n19_repeat : Repeat {
    collection = depot_n19_of
    item = "parcel"
    key = depot_key_u
    body = depot_n20
}

depot_n19_of : Binding {
    expression = "live.data.parcels"
    resultType = "List"
    dependencies = ["live.data.parcels"]
}

depot_key_u : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n20 : Body {
    form = Call
    call = depot_n20_call
}

depot_n20_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n20_a_id]
    slots = [depot_n20_children]
}

depot_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcel"
}

depot_n20_children : SlotFill {
    slot = "children"
    content = [depot_n21, depot_n22]
}

depot_n21 : Body {
    form = Call
    call = depot_n21_call
}

depot_n21_call : Call {
    component = ui::kit::kitLabel
    arguments = [depot_n21_a_id]
    slots = [depot_n21_children]
}

depot_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n21_children : SlotFill {
    slot = "children"
    content = [depot_n21_text]
}

depot_n21_text : Body {
    form = TextRuns
    runs = depot_n21_runs
}

depot_n21_runs : TextRuns {
    runs = [depot_n21_r0]
}

depot_n21_r0 : Run {
    form = Binding
    binding = depot_n21_r0_v
}

depot_n21_r0_v : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n22 : Body {
    form = Call
    call = depot_n22_call
}

depot_n22_call : Call {
    component = ui::kit::kitStepTrack
    arguments = [depot_n22_a_id]
    slots = [depot_n22_children]
}

depot_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "track"
}

depot_n22_children : SlotFill {
    slot = "children"
    content = [depot_n23]
}

depot_n23 : Body {
    form = Repeat
    repeat = depot_n23_repeat
}

depot_n23_repeat : Repeat {
    collection = depot_n23_of
    item = "step"
    keyBy = Index
    body = depot_n24
}

depot_n23_of : Binding {
    expression = "parcel.steps"
    resultType = "List"
    dependencies = ["parcel.steps"]
}

depot_n24 : Body {
    form = Call
    call = depot_n24_call
}

depot_n24_call : Call {
    component = ui::kit::kitStep
    arguments = [depot_n24_a_id, depot_n24_a_name, depot_n24_a_state, depot_n24_a_tones]
}

depot_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "step"
}

depot_n24_a_name : Argument {
    parameter = "name"
    form = Binding
    value = depot_n24_a_name_v
}

depot_n24_a_name_v : Binding {
    expression = "step.name"
    dependencies = ["step.name"]
}

depot_n24_a_state : Argument {
    parameter = "state"
    form = Binding
    value = depot_n24_a_state_v
}

depot_n24_a_state_v : Binding {
    expression = "step.state"
    dependencies = ["step.state"]
}

depot_n24_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"
}

depot_n25 : Body {
    form = Call
    call = depot_n25_call
}

depot_n25_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n25_a_id, depot_n25_a_label]
    slots = [depot_n25_children]
}

depot_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scans"
}

depot_n25_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Scans of today"
}

depot_n25_children : SlotFill {
    slot = "children"
    content = [depot_n26]
}

depot_n26 : Body {
    form = Repeat
    repeat = depot_n26_repeat
}

depot_n26_repeat : Repeat {
    collection = depot_n26_of
    item = "scan"
    key = depot_key_ab
    body = depot_n27
}

depot_n26_of : Binding {
    expression = "live.data.scans"
    resultType = "List"
    dependencies = ["live.data.scans"]
}

depot_key_ab : Binding {
    expression = "scan.number"
    dependencies = ["scan.number"]
}

depot_n27 : Body {
    form = Call
    call = depot_n27_call
}

depot_n27_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n27_a_id]
    slots = [depot_n27_children]
}

depot_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scan"
}

depot_n27_children : SlotFill {
    slot = "children"
    content = [depot_n28, depot_n29, depot_n30, depot_n31]
}

depot_n28 : Body {
    form = Call
    call = depot_n28_call
}

depot_n28_call : Call {
    component = ui::kit::kitClockTime
    arguments = [depot_n28_a_id, depot_n28_a_at]
}

depot_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "when"
}

depot_n28_a_at : Argument {
    parameter = "at"
    form = Binding
    value = depot_n28_a_at_v
}

depot_n28_a_at_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n29 : Body {
    form = Call
    call = depot_n29_call
}

depot_n29_call : Call {
    component = ui::kit::kitParagraph
    arguments = [depot_n29_a_id]
    slots = [depot_n29_children]
}

depot_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "what"
}

depot_n29_children : SlotFill {
    slot = "children"
    content = [depot_n29_text]
}

depot_n29_text : Body {
    form = TextRuns
    runs = depot_n29_runs
}

depot_n29_runs : TextRuns {
    runs = [depot_n29_r0]
}

depot_n29_r0 : Run {
    form = Binding
    binding = depot_n29_r0_v
}

depot_n29_r0_v : Binding {
    expression = "scan.what"
    dependencies = ["scan.what"]
}

depot_n30 : Body {
    form = Call
    call = depot_n30_call
}

depot_n30_call : Call {
    component = ui::kit::kitAge
    arguments = [depot_n30_a_id, depot_n30_a_since, depot_n30_a_until, depot_n30_a_asOf]
}

depot_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "age"
}

depot_n30_a_since : Argument {
    parameter = "since"
    form = Binding
    value = depot_n30_a_since_v
}

depot_n30_a_since_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n30_a_until : Argument {
    parameter = "until"
    form = Binding
    value = depot_n30_a_until_v
}

depot_n30_a_until_v : Binding {
    expression = "scan.ended"
    dependencies = ["scan.ended"]
}

depot_n30_a_asOf : Argument {
    parameter = "asOf"
    form = Binding
    value = depot_n30_a_asOf_v
}

depot_n30_a_asOf_v : Binding {
    expression = "live.data.at"
    dependencies = ["live.data.at"]
}

depot_n31 : Body {
    form = Call
    call = depot_n31_call
}

depot_n31_call : Call {
    component = ui::kit::kitBadge
    arguments = [depot_n31_a_id, depot_n31_a_tone, depot_n31_a_tones]
    slots = [depot_n31_children]
}

depot_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n31_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = depot_n31_a_tone_v
}

depot_n31_a_tone_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}

depot_n31_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Going=info, Fine=ok, Damaged=error, *=neutral"
}

depot_n31_children : SlotFill {
    slot = "children"
    content = [depot_n31_text]
}

depot_n31_text : Body {
    form = TextRuns
    runs = depot_n31_runs
}

depot_n31_runs : TextRuns {
    runs = [depot_n31_r0]
}

depot_n31_r0 : Run {
    form = Binding
    binding = depot_n31_r0_v
}

depot_n31_r0_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}
