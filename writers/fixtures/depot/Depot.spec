spec 0.1

package depot

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# Parcels on their way through a depot, each with its steps as a track; four known when the page is built, and those the page reads from its service.
depot : Component {
    symbol = "Depot"
    parameters = [depot_p_parcels]
    body = depot_n0
}

depot_p_parcels : Parameter {
    name = "parcels"
    valueType = "List<yard::Parcel>"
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
    content = [depot_n1, depot_n2, depot_n9]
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
    form = Query
    query = depot_n9_query
}

depot_n9_query : Query {
    source = parcelList
    as = "live"
    body = depot_n10
}

depot_n10 : Body {
    form = Call
    call = depot_n10_call
}

depot_n10_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [depot_n10_a_id, depot_n10_a_label]
    slots = [depot_n10_children]
}

depot_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "live"
}

depot_n10_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Parcels of today"
}

depot_n10_children : SlotFill {
    slot = "children"
    content = [depot_n11]
}

depot_n11 : Body {
    form = Repeat
    repeat = depot_n11_repeat
}

depot_n11_repeat : Repeat {
    collection = depot_n11_of
    item = "parcel"
    key = depot_key_m
    body = depot_n12
}

depot_n11_of : Binding {
    expression = "live.data.parcels"
    resultType = "List"
    dependencies = ["live.data.parcels"]
}

depot_key_m : Binding {
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n12 : Body {
    form = Call
    call = depot_n12_call
}

depot_n12_call : Call {
    component = ui::kit::kitInline
    arguments = [depot_n12_a_id]
    slots = [depot_n12_children]
}

depot_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parcel"
}

depot_n12_children : SlotFill {
    slot = "children"
    content = [depot_n13, depot_n14]
}

depot_n13 : Body {
    form = Call
    call = depot_n13_call
}

depot_n13_call : Call {
    component = ui::kit::kitLabel
    arguments = [depot_n13_a_id]
    slots = [depot_n13_children]
}

depot_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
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
    expression = "parcel.name"
    dependencies = ["parcel.name"]
}

depot_n14 : Body {
    form = Call
    call = depot_n14_call
}

depot_n14_call : Call {
    component = ui::kit::kitStepTrack
    arguments = [depot_n14_a_id]
    slots = [depot_n14_children]
}

depot_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "track"
}

depot_n14_children : SlotFill {
    slot = "children"
    content = [depot_n15]
}

depot_n15 : Body {
    form = Repeat
    repeat = depot_n15_repeat
}

depot_n15_repeat : Repeat {
    collection = depot_n15_of
    item = "step"
    keyBy = Index
    body = depot_n16
}

depot_n15_of : Binding {
    expression = "parcel.steps"
    resultType = "List"
    dependencies = ["parcel.steps"]
}

depot_n16 : Body {
    form = Call
    call = depot_n16_call
}

depot_n16_call : Call {
    component = ui::kit::kitStep
    arguments = [depot_n16_a_id, depot_n16_a_name, depot_n16_a_state, depot_n16_a_tones]
}

depot_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "step"
}

depot_n16_a_name : Argument {
    parameter = "name"
    form = Binding
    value = depot_n16_a_name_v
}

depot_n16_a_name_v : Binding {
    expression = "step.name"
    dependencies = ["step.name"]
}

depot_n16_a_state : Argument {
    parameter = "state"
    form = Binding
    value = depot_n16_a_state_v
}

depot_n16_a_state_v : Binding {
    expression = "step.state"
    dependencies = ["step.state"]
}

depot_n16_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"
}
