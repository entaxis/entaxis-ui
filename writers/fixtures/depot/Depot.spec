spec 0.1

package depot

use ui::{Argument, Binding, Body, Call, Component, Element, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# Parcels on their way through a depot, each with its steps as a track, and the scans of a day, each with its time, how long it took and its result, and the trips of its vans as a table with figures, their totals and columns to sort by; those known when the page is built, and those the page reads from its service.
depot : Component {
    symbol = "Depot"
    parameters = [depot_p_parcels, depot_p_scans, depot_p_trips]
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

depot_p_trips : Parameter {
    name = "trips"
    valueType = "List<yard::Trip>"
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
    content = [depot_n1, depot_n2, depot_n9, depot_n16, depot_n50]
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
    form = Call
    call = depot_n16_call
}

depot_n16_call : Call {
    component = ui::kit::kitFiltered
    arguments = [depot_n16_a_id]
    slots = [depot_n16_children]
}

depot_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "vans"
}

depot_n16_children : SlotFill {
    slot = "children"
    content = [depot_n17, depot_n21]
}

depot_n17 : Body {
    form = Call
    call = depot_n17_call
}

depot_n17_call : Call {
    component = ui::kit::kitFilter
    arguments = [depot_n17_a_id, depot_n17_a_label, depot_n17_a_facet]
    slots = [depot_n17_children]
}

depot_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n17_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Result"
}

depot_n17_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "result"
}

depot_n17_children : SlotFill {
    slot = "children"
    content = [depot_n18, depot_n19, depot_n20]
}

depot_n18 : Body {
    form = Call
    call = depot_n18_call
}

depot_n18_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [depot_n18_a_id]
    slots = [depot_n18_children]
}

depot_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "all"
}

depot_n18_children : SlotFill {
    slot = "children"
    content = [depot_n18_text]
}

depot_n18_text : Body {
    form = TextRuns
    runs = depot_n18_runs
}

depot_n18_runs : TextRuns {
    runs = [depot_n18_r0]
}

depot_n18_r0 : Run {
    form = Literal
    literal = "All"
}

depot_n19 : Body {
    form = Call
    call = depot_n19_call
}

depot_n19_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [depot_n19_a_id, depot_n19_a_value]
    slots = [depot_n19_children]
}

depot_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fine"
}

depot_n19_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Fine"
}

depot_n19_children : SlotFill {
    slot = "children"
    content = [depot_n19_text]
}

depot_n19_text : Body {
    form = TextRuns
    runs = depot_n19_runs
}

depot_n19_runs : TextRuns {
    runs = [depot_n19_r0]
}

depot_n19_r0 : Run {
    form = Literal
    literal = "Fine"
}

depot_n20 : Body {
    form = Call
    call = depot_n20_call
}

depot_n20_call : Call {
    component = ui::kit::kitFilterOption
    arguments = [depot_n20_a_id, depot_n20_a_value]
    slots = [depot_n20_children]
}

depot_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "damaged"
}

depot_n20_a_value : Argument {
    parameter = "value"
    form = Literal
    literal = "Damaged"
}

depot_n20_children : SlotFill {
    slot = "children"
    content = [depot_n20_text]
}

depot_n20_text : Body {
    form = TextRuns
    runs = depot_n20_runs
}

depot_n20_runs : TextRuns {
    runs = [depot_n20_r0]
}

depot_n20_r0 : Run {
    form = Literal
    literal = "Damaged"
}

depot_n21 : Body {
    form = Call
    call = depot_n21_call
}

depot_n21_call : Call {
    component = ui::kit::kitDataTable
    arguments = [depot_n21_a_id]
    slots = [depot_n21_children]
}

depot_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trips"
}

depot_n21_children : SlotFill {
    slot = "children"
    content = [depot_n22, depot_n23, depot_n31, depot_n42]
}

depot_n22 : Body {
    form = Call
    call = depot_n22_call
}

depot_n22_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [depot_n22_a_id]
    slots = [depot_n22_children]
}

depot_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

depot_n22_children : SlotFill {
    slot = "children"
    content = [depot_n22_text]
}

depot_n22_text : Body {
    form = TextRuns
    runs = depot_n22_runs
}

depot_n22_runs : TextRuns {
    runs = [depot_n22_r0]
}

depot_n22_r0 : Run {
    form = Literal
    literal = "Known trips"
}

depot_n23 : Body {
    form = Element
    element = depot_n23_el
}

depot_n23_el : Element {
    id = "head"
    kind = TableRow
    children = [depot_n24, depot_n25, depot_n26, depot_n27, depot_n28, depot_n29, depot_n30]
}

depot_n24 : Body {
    form = Call
    call = depot_n24_call
}

depot_n24_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n24_a_id]
    slots = [depot_n24_children]
}

depot_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n24_children : SlotFill {
    slot = "children"
    content = [depot_n24_text]
}

depot_n24_text : Body {
    form = TextRuns
    runs = depot_n24_runs
}

depot_n24_runs : TextRuns {
    runs = [depot_n24_r0]
}

depot_n24_r0 : Run {
    form = Literal
    literal = "Van"
}

depot_n25 : Body {
    form = Call
    call = depot_n25_call
}

depot_n25_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n25_a_id]
    slots = [depot_n25_children]
}

depot_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n25_children : SlotFill {
    slot = "children"
    content = [depot_n25_text]
}

depot_n25_text : Body {
    form = TextRuns
    runs = depot_n25_runs
}

depot_n25_runs : TextRuns {
    runs = [depot_n25_r0]
}

depot_n25_r0 : Run {
    form = Literal
    literal = "Begun"
}

depot_n26 : Body {
    form = Call
    call = depot_n26_call
}

depot_n26_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n26_a_id]
    slots = [depot_n26_children]
}

depot_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n26_children : SlotFill {
    slot = "children"
    content = [depot_n26_text]
}

depot_n26_text : Body {
    form = TextRuns
    runs = depot_n26_runs
}

depot_n26_runs : TextRuns {
    runs = [depot_n26_r0]
}

depot_n26_r0 : Run {
    form = Literal
    literal = "Stops"
}

depot_n27 : Body {
    form = Call
    call = depot_n27_call
}

depot_n27_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n27_a_id]
    slots = [depot_n27_children]
}

depot_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n27_children : SlotFill {
    slot = "children"
    content = [depot_n27_text]
}

depot_n27_text : Body {
    form = TextRuns
    runs = depot_n27_runs
}

depot_n27_runs : TextRuns {
    runs = [depot_n27_r0]
}

depot_n27_r0 : Run {
    form = Literal
    literal = "Waited"
}

depot_n28 : Body {
    form = Call
    call = depot_n28_call
}

depot_n28_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n28_a_id]
    slots = [depot_n28_children]
}

depot_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n28_children : SlotFill {
    slot = "children"
    content = [depot_n28_text]
}

depot_n28_text : Body {
    form = TextRuns
    runs = depot_n28_runs
}

depot_n28_runs : TextRuns {
    runs = [depot_n28_r0]
}

depot_n28_r0 : Run {
    form = Literal
    literal = "Load"
}

depot_n29 : Body {
    form = Call
    call = depot_n29_call
}

depot_n29_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n29_a_id]
    slots = [depot_n29_children]
}

depot_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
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
    form = Literal
    literal = "Cost"
}

depot_n30 : Body {
    form = Call
    call = depot_n30_call
}

depot_n30_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n30_a_id]
    slots = [depot_n30_children]
}

depot_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n30_children : SlotFill {
    slot = "children"
    content = [depot_n30_text]
}

depot_n30_text : Body {
    form = TextRuns
    runs = depot_n30_runs
}

depot_n30_runs : TextRuns {
    runs = [depot_n30_r0]
}

depot_n30_r0 : Run {
    form = Literal
    literal = "Result"
}

depot_n31 : Body {
    form = Repeat
    repeat = depot_n31_repeat
}

depot_n31_repeat : Repeat {
    collection = depot_n31_of
    item = "trip"
    key = depot_key_ag
    body = depot_n32
}

depot_n31_of : Binding {
    expression = "trips"
    resultType = "List"
    dependencies = ["trips"]
}

depot_key_ag : Binding {
    expression = "trip.name"
    dependencies = ["trip.name"]
}

depot_n32 : Body {
    form = Element
    element = depot_n32_el
}

depot_n32_el : Element {
    id = "trip"
    kind = TableRow
    children = [depot_n33, depot_n34, depot_n36, depot_n37, depot_n38, depot_n39, depot_n40]
}

depot_n33 : Body {
    form = Call
    call = depot_n33_call
}

depot_n33_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n33_a_id]
    slots = [depot_n33_children]
}

depot_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n33_children : SlotFill {
    slot = "children"
    content = [depot_n33_text]
}

depot_n33_text : Body {
    form = TextRuns
    runs = depot_n33_runs
}

depot_n33_runs : TextRuns {
    runs = [depot_n33_r0]
}

depot_n33_r0 : Run {
    form = Binding
    binding = depot_n33_r0_v
}

depot_n33_r0_v : Binding {
    expression = "trip.name"
    dependencies = ["trip.name"]
}

depot_n34 : Body {
    form = Call
    call = depot_n34_call
}

depot_n34_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n34_a_id]
    slots = [depot_n34_children]
}

depot_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n34_children : SlotFill {
    slot = "children"
    content = [depot_n35]
}

depot_n35 : Body {
    form = Call
    call = depot_n35_call
}

depot_n35_call : Call {
    component = ui::kit::kitClockTime
    arguments = [depot_n35_a_id, depot_n35_a_at]
}

depot_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "at"
}

depot_n35_a_at : Argument {
    parameter = "at"
    form = Binding
    value = depot_n35_a_at_v
}

depot_n35_a_at_v : Binding {
    expression = "trip.begun"
    dependencies = ["trip.begun"]
}

depot_n36 : Body {
    form = Call
    call = depot_n36_call
}

depot_n36_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n36_a_id, depot_n36_a_number]
}

depot_n36_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n36_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n36_a_number_v
}

depot_n36_a_number_v : Binding {
    expression = "trip.stops"
    dependencies = ["trip.stops"]
}

depot_n37 : Body {
    form = Call
    call = depot_n37_call
}

depot_n37_call : Call {
    component = ui::kit::kitDurationCell
    arguments = [depot_n37_a_id, depot_n37_a_duration]
}

depot_n37_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n37_a_duration : Argument {
    parameter = "duration"
    form = Binding
    value = depot_n37_a_duration_v
}

depot_n37_a_duration_v : Binding {
    expression = "trip.waited"
    dependencies = ["trip.waited"]
}

depot_n38 : Body {
    form = Call
    call = depot_n38_call
}

depot_n38_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n38_a_id, depot_n38_a_number, depot_n38_a_unit]
}

depot_n38_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n38_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n38_a_number_v
}

depot_n38_a_number_v : Binding {
    expression = "trip.load"
    dependencies = ["trip.load"]
}

depot_n38_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "kg"
}

depot_n39 : Body {
    form = Call
    call = depot_n39_call
}

depot_n39_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n39_a_id, depot_n39_a_number, depot_n39_a_unit, depot_n39_a_digits]
}

depot_n39_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
}

depot_n39_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n39_a_number_v
}

depot_n39_a_number_v : Binding {
    expression = "trip.cost"
    dependencies = ["trip.cost"]
}

depot_n39_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "cents"
}

depot_n39_a_digits : Argument {
    parameter = "digits"
    form = Binding
    value = depot_n39_a_digits_v
}

depot_n39_a_digits_v : Binding {
    expression = "2"
}

depot_n40 : Body {
    form = Call
    call = depot_n40_call
}

depot_n40_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n40_a_id]
    slots = [depot_n40_children]
}

depot_n40_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n40_children : SlotFill {
    slot = "children"
    content = [depot_n41]
}

depot_n41 : Body {
    form = Call
    call = depot_n41_call
}

depot_n41_call : Call {
    component = ui::kit::kitBadge
    arguments = [depot_n41_a_id, depot_n41_a_facet, depot_n41_a_tone, depot_n41_a_tones]
    slots = [depot_n41_children]
}

depot_n41_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "badge"
}

depot_n41_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "result"
}

depot_n41_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = depot_n41_a_tone_v
}

depot_n41_a_tone_v : Binding {
    expression = "trip.result"
    dependencies = ["trip.result"]
}

depot_n41_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Going=info, Fine=ok, Damaged=error, *=neutral"
}

depot_n41_children : SlotFill {
    slot = "children"
    content = [depot_n41_text]
}

depot_n41_text : Body {
    form = TextRuns
    runs = depot_n41_runs
}

depot_n41_runs : TextRuns {
    runs = [depot_n41_r0]
}

depot_n41_r0 : Run {
    form = Binding
    binding = depot_n41_r0_v
}

depot_n41_r0_v : Binding {
    expression = "trip.result"
    dependencies = ["trip.result"]
}

depot_n42 : Body {
    form = Element
    element = depot_n42_el
}

depot_n42_el : Element {
    id = "total"
    kind = TableRow
    children = [depot_n43, depot_n44, depot_n45, depot_n46, depot_n47, depot_n48, depot_n49]
}

depot_n43 : Body {
    form = Call
    call = depot_n43_call
}

depot_n43_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [depot_n43_a_id]
    slots = [depot_n43_children]
}

depot_n43_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n43_children : SlotFill {
    slot = "children"
    content = [depot_n43_text]
}

depot_n43_text : Body {
    form = TextRuns
    runs = depot_n43_runs
}

depot_n43_runs : TextRuns {
    runs = [depot_n43_r0]
}

depot_n43_r0 : Run {
    form = Literal
    literal = "Total"
}

depot_n44 : Body {
    form = Call
    call = depot_n44_call
}

depot_n44_call : Call {
    component = ui::kit::kitEmptyCell
    arguments = [depot_n44_a_id]
}

depot_n44_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n45 : Body {
    form = Call
    call = depot_n45_call
}

depot_n45_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n45_a_id]
}

depot_n45_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n46 : Body {
    form = Call
    call = depot_n46_call
}

depot_n46_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n46_a_id]
}

depot_n46_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n47 : Body {
    form = Call
    call = depot_n47_call
}

depot_n47_call : Call {
    component = ui::kit::kitLargestCell
    arguments = [depot_n47_a_id, depot_n47_a_unit]
}

depot_n47_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n47_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "kg"
}

depot_n48 : Body {
    form = Call
    call = depot_n48_call
}

depot_n48_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n48_a_id, depot_n48_a_unit, depot_n48_a_digits]
}

depot_n48_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
}

depot_n48_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "cents"
}

depot_n48_a_digits : Argument {
    parameter = "digits"
    form = Binding
    value = depot_n48_a_digits_v
}

depot_n48_a_digits_v : Binding {
    expression = "2"
}

depot_n49 : Body {
    form = Call
    call = depot_n49_call
}

depot_n49_call : Call {
    component = ui::kit::kitEmptyCell
    arguments = [depot_n49_a_id]
}

depot_n49_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n50 : Body {
    form = Query
    query = depot_n50_query
}

depot_n50_query : Query {
    source = parcelList
    as = "live"
    body = depot_n51
}

depot_n51 : Body {
    form = Call
    call = depot_n51_call
}

depot_n51_call : Call {
    component = ui::kit::kitStack
    arguments = [depot_n51_a_id]
    slots = [depot_n51_children]
}

depot_n51_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "today"
}

depot_n51_children : SlotFill {
    slot = "children"
    content = [depot_n52, depot_n59, depot_n66]
}

depot_n52 : Body {
    form = Call
    call = depot_n52_call
}

depot_n52_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n52_a_id, depot_n52_a_label, depot_n52_a_emptyMessage]
    slots = [depot_n52_children]
}

depot_n52_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

depot_n52_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Parcels of today"
}

depot_n52_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "No parcels yet"
}

depot_n52_children : SlotFill {
    slot = "children"
    content = [depot_n53]
}

depot_n53 : Body {
    form = Repeat
    repeat = depot_n53_repeat
}

depot_n53_repeat : Repeat {
    collection = depot_n53_of
    item = "parcel"
    key = depot_key_bc
    body = depot_n54
}

depot_n53_of : Binding {
    expression = "live.data.parcels"
    resultType = "List"
    dependencies = ["live.data.parcels"]
}

depot_key_bc : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n54 : Body {
    form = Call
    call = depot_n54_call
}

depot_n54_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n54_a_id]
    slots = [depot_n54_children]
}

depot_n54_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcel"
}

depot_n54_children : SlotFill {
    slot = "children"
    content = [depot_n55, depot_n56]
}

depot_n55 : Body {
    form = Call
    call = depot_n55_call
}

depot_n55_call : Call {
    component = ui::kit::kitLabel
    arguments = [depot_n55_a_id]
    slots = [depot_n55_children]
}

depot_n55_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n55_children : SlotFill {
    slot = "children"
    content = [depot_n55_text]
}

depot_n55_text : Body {
    form = TextRuns
    runs = depot_n55_runs
}

depot_n55_runs : TextRuns {
    runs = [depot_n55_r0]
}

depot_n55_r0 : Run {
    form = Binding
    binding = depot_n55_r0_v
}

depot_n55_r0_v : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n56 : Body {
    form = Call
    call = depot_n56_call
}

depot_n56_call : Call {
    component = ui::kit::kitStepTrack
    arguments = [depot_n56_a_id]
    slots = [depot_n56_children]
}

depot_n56_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "track"
}

depot_n56_children : SlotFill {
    slot = "children"
    content = [depot_n57]
}

depot_n57 : Body {
    form = Repeat
    repeat = depot_n57_repeat
}

depot_n57_repeat : Repeat {
    collection = depot_n57_of
    item = "step"
    keyBy = Index
    body = depot_n58
}

depot_n57_of : Binding {
    expression = "parcel.steps"
    resultType = "List"
    dependencies = ["parcel.steps"]
}

depot_n58 : Body {
    form = Call
    call = depot_n58_call
}

depot_n58_call : Call {
    component = ui::kit::kitStep
    arguments = [depot_n58_a_id, depot_n58_a_name, depot_n58_a_state, depot_n58_a_tones]
}

depot_n58_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "step"
}

depot_n58_a_name : Argument {
    parameter = "name"
    form = Binding
    value = depot_n58_a_name_v
}

depot_n58_a_name_v : Binding {
    expression = "step.name"
    dependencies = ["step.name"]
}

depot_n58_a_state : Argument {
    parameter = "state"
    form = Binding
    value = depot_n58_a_state_v
}

depot_n58_a_state_v : Binding {
    expression = "step.state"
    dependencies = ["step.state"]
}

depot_n58_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"
}

depot_n59 : Body {
    form = Call
    call = depot_n59_call
}

depot_n59_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n59_a_id, depot_n59_a_label, depot_n59_a_emptyMessage]
    slots = [depot_n59_children]
}

depot_n59_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scans"
}

depot_n59_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Scans of today"
}

depot_n59_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "No scans yet"
}

depot_n59_children : SlotFill {
    slot = "children"
    content = [depot_n60]
}

depot_n60 : Body {
    form = Repeat
    repeat = depot_n60_repeat
}

depot_n60_repeat : Repeat {
    collection = depot_n60_of
    item = "scan"
    key = depot_key_bj
    body = depot_n61
}

depot_n60_of : Binding {
    expression = "live.data.scans"
    resultType = "List"
    dependencies = ["live.data.scans"]
}

depot_key_bj : Binding {
    expression = "scan.number"
    dependencies = ["scan.number"]
}

depot_n61 : Body {
    form = Call
    call = depot_n61_call
}

depot_n61_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n61_a_id]
    slots = [depot_n61_children]
}

depot_n61_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scan"
}

depot_n61_children : SlotFill {
    slot = "children"
    content = [depot_n62, depot_n63, depot_n64, depot_n65]
}

depot_n62 : Body {
    form = Call
    call = depot_n62_call
}

depot_n62_call : Call {
    component = ui::kit::kitClockTime
    arguments = [depot_n62_a_id, depot_n62_a_at]
}

depot_n62_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "when"
}

depot_n62_a_at : Argument {
    parameter = "at"
    form = Binding
    value = depot_n62_a_at_v
}

depot_n62_a_at_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n63 : Body {
    form = Call
    call = depot_n63_call
}

depot_n63_call : Call {
    component = ui::kit::kitParagraph
    arguments = [depot_n63_a_id]
    slots = [depot_n63_children]
}

depot_n63_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "what"
}

depot_n63_children : SlotFill {
    slot = "children"
    content = [depot_n63_text]
}

depot_n63_text : Body {
    form = TextRuns
    runs = depot_n63_runs
}

depot_n63_runs : TextRuns {
    runs = [depot_n63_r0]
}

depot_n63_r0 : Run {
    form = Binding
    binding = depot_n63_r0_v
}

depot_n63_r0_v : Binding {
    expression = "scan.what"
    dependencies = ["scan.what"]
}

depot_n64 : Body {
    form = Call
    call = depot_n64_call
}

depot_n64_call : Call {
    component = ui::kit::kitAge
    arguments = [depot_n64_a_id, depot_n64_a_since, depot_n64_a_until, depot_n64_a_asOf]
}

depot_n64_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "age"
}

depot_n64_a_since : Argument {
    parameter = "since"
    form = Binding
    value = depot_n64_a_since_v
}

depot_n64_a_since_v : Binding {
    expression = "scan.begun"
    dependencies = ["scan.begun"]
}

depot_n64_a_until : Argument {
    parameter = "until"
    form = Binding
    value = depot_n64_a_until_v
}

depot_n64_a_until_v : Binding {
    expression = "scan.ended"
    dependencies = ["scan.ended"]
}

depot_n64_a_asOf : Argument {
    parameter = "asOf"
    form = Binding
    value = depot_n64_a_asOf_v
}

depot_n64_a_asOf_v : Binding {
    expression = "live.data.at"
    dependencies = ["live.data.at"]
}

depot_n65 : Body {
    form = Call
    call = depot_n65_call
}

depot_n65_call : Call {
    component = ui::kit::kitBadge
    arguments = [depot_n65_a_id, depot_n65_a_tone, depot_n65_a_tones]
    slots = [depot_n65_children]
}

depot_n65_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n65_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = depot_n65_a_tone_v
}

depot_n65_a_tone_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}

depot_n65_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Going=info, Fine=ok, Damaged=error, *=neutral"
}

depot_n65_children : SlotFill {
    slot = "children"
    content = [depot_n65_text]
}

depot_n65_text : Body {
    form = TextRuns
    runs = depot_n65_runs
}

depot_n65_runs : TextRuns {
    runs = [depot_n65_r0]
}

depot_n65_r0 : Run {
    form = Binding
    binding = depot_n65_r0_v
}

depot_n65_r0_v : Binding {
    expression = "scan.result"
    dependencies = ["scan.result"]
}

depot_n66 : Body {
    form = Call
    call = depot_n66_call
}

depot_n66_call : Call {
    component = ui::kit::kitDataTable
    arguments = [depot_n66_a_id, depot_n66_a_emptyMessage]
    slots = [depot_n66_children]
}

depot_n66_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "vans"
}

depot_n66_a_emptyMessage : Argument {
    parameter = "emptyMessage"
    form = Literal
    literal = "No trips yet"
}

depot_n66_children : SlotFill {
    slot = "children"
    content = [depot_n67, depot_n68, depot_n76, depot_n87]
}

depot_n67 : Body {
    form = Call
    call = depot_n67_call
}

depot_n67_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [depot_n67_a_id]
    slots = [depot_n67_children]
}

depot_n67_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

depot_n67_children : SlotFill {
    slot = "children"
    content = [depot_n67_text]
}

depot_n67_text : Body {
    form = TextRuns
    runs = depot_n67_runs
}

depot_n67_runs : TextRuns {
    runs = [depot_n67_r0]
}

depot_n67_r0 : Run {
    form = Literal
    literal = "Trips of today"
}

depot_n68 : Body {
    form = Element
    element = depot_n68_el
}

depot_n68_el : Element {
    id = "head"
    kind = TableRow
    children = [depot_n69, depot_n70, depot_n71, depot_n72, depot_n73, depot_n74, depot_n75]
}

depot_n69 : Body {
    form = Call
    call = depot_n69_call
}

depot_n69_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n69_a_id]
    slots = [depot_n69_children]
}

depot_n69_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n69_children : SlotFill {
    slot = "children"
    content = [depot_n69_text]
}

depot_n69_text : Body {
    form = TextRuns
    runs = depot_n69_runs
}

depot_n69_runs : TextRuns {
    runs = [depot_n69_r0]
}

depot_n69_r0 : Run {
    form = Literal
    literal = "Van"
}

depot_n70 : Body {
    form = Call
    call = depot_n70_call
}

depot_n70_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n70_a_id]
    slots = [depot_n70_children]
}

depot_n70_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n70_children : SlotFill {
    slot = "children"
    content = [depot_n70_text]
}

depot_n70_text : Body {
    form = TextRuns
    runs = depot_n70_runs
}

depot_n70_runs : TextRuns {
    runs = [depot_n70_r0]
}

depot_n70_r0 : Run {
    form = Literal
    literal = "Begun"
}

depot_n71 : Body {
    form = Call
    call = depot_n71_call
}

depot_n71_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n71_a_id]
    slots = [depot_n71_children]
}

depot_n71_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n71_children : SlotFill {
    slot = "children"
    content = [depot_n71_text]
}

depot_n71_text : Body {
    form = TextRuns
    runs = depot_n71_runs
}

depot_n71_runs : TextRuns {
    runs = [depot_n71_r0]
}

depot_n71_r0 : Run {
    form = Literal
    literal = "Stops"
}

depot_n72 : Body {
    form = Call
    call = depot_n72_call
}

depot_n72_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n72_a_id]
    slots = [depot_n72_children]
}

depot_n72_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n72_children : SlotFill {
    slot = "children"
    content = [depot_n72_text]
}

depot_n72_text : Body {
    form = TextRuns
    runs = depot_n72_runs
}

depot_n72_runs : TextRuns {
    runs = [depot_n72_r0]
}

depot_n72_r0 : Run {
    form = Literal
    literal = "Waited"
}

depot_n73 : Body {
    form = Call
    call = depot_n73_call
}

depot_n73_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n73_a_id]
    slots = [depot_n73_children]
}

depot_n73_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n73_children : SlotFill {
    slot = "children"
    content = [depot_n73_text]
}

depot_n73_text : Body {
    form = TextRuns
    runs = depot_n73_runs
}

depot_n73_runs : TextRuns {
    runs = [depot_n73_r0]
}

depot_n73_r0 : Run {
    form = Literal
    literal = "Load"
}

depot_n74 : Body {
    form = Call
    call = depot_n74_call
}

depot_n74_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n74_a_id]
    slots = [depot_n74_children]
}

depot_n74_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
}

depot_n74_children : SlotFill {
    slot = "children"
    content = [depot_n74_text]
}

depot_n74_text : Body {
    form = TextRuns
    runs = depot_n74_runs
}

depot_n74_runs : TextRuns {
    runs = [depot_n74_r0]
}

depot_n74_r0 : Run {
    form = Literal
    literal = "Cost"
}

depot_n75 : Body {
    form = Call
    call = depot_n75_call
}

depot_n75_call : Call {
    component = ui::kit::kitSortHeader
    arguments = [depot_n75_a_id]
    slots = [depot_n75_children]
}

depot_n75_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n75_children : SlotFill {
    slot = "children"
    content = [depot_n75_text]
}

depot_n75_text : Body {
    form = TextRuns
    runs = depot_n75_runs
}

depot_n75_runs : TextRuns {
    runs = [depot_n75_r0]
}

depot_n75_r0 : Run {
    form = Literal
    literal = "Result"
}

depot_n76 : Body {
    form = Repeat
    repeat = depot_n76_repeat
}

depot_n76_repeat : Repeat {
    collection = depot_n76_of
    item = "trip"
    key = depot_key_bz
    body = depot_n77
}

depot_n76_of : Binding {
    expression = "live.data.trips"
    resultType = "List"
    dependencies = ["live.data.trips"]
}

depot_key_bz : Binding {
    expression = "trip.name"
    dependencies = ["trip.name"]
}

depot_n77 : Body {
    form = Element
    element = depot_n77_el
}

depot_n77_el : Element {
    id = "trip"
    kind = TableRow
    children = [depot_n78, depot_n79, depot_n81, depot_n82, depot_n83, depot_n84, depot_n85]
}

depot_n78 : Body {
    form = Call
    call = depot_n78_call
}

depot_n78_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n78_a_id]
    slots = [depot_n78_children]
}

depot_n78_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n78_children : SlotFill {
    slot = "children"
    content = [depot_n78_text]
}

depot_n78_text : Body {
    form = TextRuns
    runs = depot_n78_runs
}

depot_n78_runs : TextRuns {
    runs = [depot_n78_r0]
}

depot_n78_r0 : Run {
    form = Binding
    binding = depot_n78_r0_v
}

depot_n78_r0_v : Binding {
    expression = "trip.name"
    dependencies = ["trip.name"]
}

depot_n79 : Body {
    form = Call
    call = depot_n79_call
}

depot_n79_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n79_a_id]
    slots = [depot_n79_children]
}

depot_n79_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n79_children : SlotFill {
    slot = "children"
    content = [depot_n80]
}

depot_n80 : Body {
    form = Call
    call = depot_n80_call
}

depot_n80_call : Call {
    component = ui::kit::kitClockTime
    arguments = [depot_n80_a_id, depot_n80_a_at]
}

depot_n80_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "at"
}

depot_n80_a_at : Argument {
    parameter = "at"
    form = Binding
    value = depot_n80_a_at_v
}

depot_n80_a_at_v : Binding {
    expression = "trip.begun"
    dependencies = ["trip.begun"]
}

depot_n81 : Body {
    form = Call
    call = depot_n81_call
}

depot_n81_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n81_a_id, depot_n81_a_number]
}

depot_n81_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n81_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n81_a_number_v
}

depot_n81_a_number_v : Binding {
    expression = "trip.stops"
    dependencies = ["trip.stops"]
}

depot_n82 : Body {
    form = Call
    call = depot_n82_call
}

depot_n82_call : Call {
    component = ui::kit::kitDurationCell
    arguments = [depot_n82_a_id, depot_n82_a_duration]
}

depot_n82_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n82_a_duration : Argument {
    parameter = "duration"
    form = Binding
    value = depot_n82_a_duration_v
}

depot_n82_a_duration_v : Binding {
    expression = "trip.waited"
    dependencies = ["trip.waited"]
}

depot_n83 : Body {
    form = Call
    call = depot_n83_call
}

depot_n83_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n83_a_id, depot_n83_a_number, depot_n83_a_unit]
}

depot_n83_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n83_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n83_a_number_v
}

depot_n83_a_number_v : Binding {
    expression = "trip.load"
    dependencies = ["trip.load"]
}

depot_n83_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "kg"
}

depot_n84 : Body {
    form = Call
    call = depot_n84_call
}

depot_n84_call : Call {
    component = ui::kit::kitFigureCell
    arguments = [depot_n84_a_id, depot_n84_a_number, depot_n84_a_unit, depot_n84_a_digits]
}

depot_n84_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
}

depot_n84_a_number : Argument {
    parameter = "number"
    form = Binding
    value = depot_n84_a_number_v
}

depot_n84_a_number_v : Binding {
    expression = "trip.cost"
    dependencies = ["trip.cost"]
}

depot_n84_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "cents"
}

depot_n84_a_digits : Argument {
    parameter = "digits"
    form = Binding
    value = depot_n84_a_digits_v
}

depot_n84_a_digits_v : Binding {
    expression = "2"
}

depot_n85 : Body {
    form = Call
    call = depot_n85_call
}

depot_n85_call : Call {
    component = ui::kit::kitTableCell
    arguments = [depot_n85_a_id]
    slots = [depot_n85_children]
}

depot_n85_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}

depot_n85_children : SlotFill {
    slot = "children"
    content = [depot_n86]
}

depot_n86 : Body {
    form = Call
    call = depot_n86_call
}

depot_n86_call : Call {
    component = ui::kit::kitBadge
    arguments = [depot_n86_a_id, depot_n86_a_facet, depot_n86_a_tone, depot_n86_a_tones]
    slots = [depot_n86_children]
}

depot_n86_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "badge"
}

depot_n86_a_facet : Argument {
    parameter = "facet"
    form = Literal
    literal = "result"
}

depot_n86_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = depot_n86_a_tone_v
}

depot_n86_a_tone_v : Binding {
    expression = "trip.result"
    dependencies = ["trip.result"]
}

depot_n86_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Going=info, Fine=ok, Damaged=error, *=neutral"
}

depot_n86_children : SlotFill {
    slot = "children"
    content = [depot_n86_text]
}

depot_n86_text : Body {
    form = TextRuns
    runs = depot_n86_runs
}

depot_n86_runs : TextRuns {
    runs = [depot_n86_r0]
}

depot_n86_r0 : Run {
    form = Binding
    binding = depot_n86_r0_v
}

depot_n86_r0_v : Binding {
    expression = "trip.result"
    dependencies = ["trip.result"]
}

depot_n87 : Body {
    form = Element
    element = depot_n87_el
}

depot_n87_el : Element {
    id = "total"
    kind = TableRow
    children = [depot_n88, depot_n89, depot_n90, depot_n91, depot_n92, depot_n93, depot_n94]
}

depot_n88 : Body {
    form = Call
    call = depot_n88_call
}

depot_n88_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [depot_n88_a_id]
    slots = [depot_n88_children]
}

depot_n88_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

depot_n88_children : SlotFill {
    slot = "children"
    content = [depot_n88_text]
}

depot_n88_text : Body {
    form = TextRuns
    runs = depot_n88_runs
}

depot_n88_runs : TextRuns {
    runs = [depot_n88_r0]
}

depot_n88_r0 : Run {
    form = Literal
    literal = "Total"
}

depot_n89 : Body {
    form = Call
    call = depot_n89_call
}

depot_n89_call : Call {
    component = ui::kit::kitEmptyCell
    arguments = [depot_n89_a_id]
}

depot_n89_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "begun"
}

depot_n90 : Body {
    form = Call
    call = depot_n90_call
}

depot_n90_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n90_a_id]
}

depot_n90_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stops"
}

depot_n91 : Body {
    form = Call
    call = depot_n91_call
}

depot_n91_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n91_a_id]
}

depot_n91_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "waited"
}

depot_n92 : Body {
    form = Call
    call = depot_n92_call
}

depot_n92_call : Call {
    component = ui::kit::kitLargestCell
    arguments = [depot_n92_a_id, depot_n92_a_unit]
}

depot_n92_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "load"
}

depot_n92_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "kg"
}

depot_n93 : Body {
    form = Call
    call = depot_n93_call
}

depot_n93_call : Call {
    component = ui::kit::kitSumCell
    arguments = [depot_n93_a_id, depot_n93_a_unit, depot_n93_a_digits]
}

depot_n93_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cost"
}

depot_n93_a_unit : Argument {
    parameter = "unit"
    form = Literal
    literal = "cents"
}

depot_n93_a_digits : Argument {
    parameter = "digits"
    form = Binding
    value = depot_n93_a_digits_v
}

depot_n93_a_digits_v : Binding {
    expression = "2"
}

depot_n94 : Body {
    form = Call
    call = depot_n94_call
}

depot_n94_call : Call {
    component = ui::kit::kitEmptyCell
    arguments = [depot_n94_a_id]
}

depot_n94_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "result"
}
