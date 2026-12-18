spec 0.1

package tones

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The instances of a collection, each with its state as a badge whose tone its mapping gives, any other state neutral; and a badge whose state is known when the page is built.
tones : Component {
    symbol = "Tones"
    parameters = [tones_p_collection]
    body = tones_n0
}

tones_p_collection : Parameter {
    name = "collection"
    valueType = "Text"
    default = "tickets"
}

tones_n0 : Body {
    form = Call
    call = tones_n0_call
}

tones_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [tones_n0_a_id]
    slots = [tones_n0_children]
}

tones_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "tones"
}

tones_n0_children : SlotFill {
    slot = "children"
    content = [tones_n1, tones_n2, tones_n3]
}

tones_n1 : Body {
    form = Call
    call = tones_n1_call
}

tones_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [tones_n1_a_id]
    slots = [tones_n1_children]
}

tones_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

tones_n1_children : SlotFill {
    slot = "children"
    content = [tones_n1_text]
}

tones_n1_text : Body {
    form = TextRuns
    runs = tones_n1_runs
}

tones_n1_runs : TextRuns {
    runs = [tones_n1_r0]
}

tones_n1_r0 : Run {
    form = Literal
    literal = "States"
}

tones_n2 : Body {
    form = Call
    call = tones_n2_call
}

tones_n2_call : Call {
    component = ui::kit::kitBadge
    arguments = [tones_n2_a_id, tones_n2_a_tone, tones_n2_a_tones]
    slots = [tones_n2_children]
}

tones_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fixed"
}

tones_n2_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "Closed"
}

tones_n2_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Absent=warn, Open=ok, Closed=error, *=neutral"
}

tones_n2_children : SlotFill {
    slot = "children"
    content = [tones_n2_text]
}

tones_n2_text : Body {
    form = TextRuns
    runs = tones_n2_runs
}

tones_n2_runs : TextRuns {
    runs = [tones_n2_r0]
}

tones_n2_r0 : Run {
    form = Literal
    literal = "Closed"
}

tones_n3 : Body {
    form = Query
    query = tones_n3_query
}

tones_n3_query : Query {
    source = toneInstances
    arguments = [tones_n3_a_collection]
    as = "list"
    body = tones_n4
}

tones_n3_a_collection : Argument {
    parameter = "collection"
    form = Binding
    value = tones_n3_a_collection_v
}

tones_n3_a_collection_v : Binding {
    expression = "collection"
    dependencies = ["collection"]
}

tones_n4 : Body {
    form = Call
    call = tones_n4_call
}

tones_n4_call : Call {
    component = ui::kit::kitCollection
    arguments = [tones_n4_a_id, tones_n4_a_label]
    slots = [tones_n4_children]
}

tones_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instances"
}

tones_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Instances"
}

tones_n4_children : SlotFill {
    slot = "children"
    content = [tones_n5]
}

tones_n5 : Body {
    form = Repeat
    repeat = tones_n5_repeat
}

tones_n5_repeat : Repeat {
    collection = tones_n5_of
    item = "instance"
    key = tones_n6_key
    body = tones_n6
}

tones_n5_of : Binding {
    expression = "list.data"
    resultType = "List"
    dependencies = ["list.data"]
}

tones_n6_key : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

tones_n6 : Body {
    form = Call
    call = tones_n6_call
}

tones_n6_call : Call {
    component = ui::kit::kitInline
    arguments = [tones_n6_a_id]
    slots = [tones_n6_children]
}

tones_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "row"
}

tones_n6_children : SlotFill {
    slot = "children"
    content = [tones_n7, tones_n8]
}

tones_n7 : Body {
    form = Call
    call = tones_n7_call
}

tones_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [tones_n7_a_id]
    slots = [tones_n7_children]
}

tones_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

tones_n7_children : SlotFill {
    slot = "children"
    content = [tones_n7_text]
}

tones_n7_text : Body {
    form = TextRuns
    runs = tones_n7_runs
}

tones_n7_runs : TextRuns {
    runs = [tones_n7_r0]
}

tones_n7_r0 : Run {
    form = Binding
    binding = tones_n7_r0_v
}

tones_n7_r0_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

tones_n8 : Body {
    form = Call
    call = tones_n8_call
}

tones_n8_call : Call {
    component = ui::kit::kitBadge
    arguments = [tones_n8_a_id, tones_n8_a_tone, tones_n8_a_tones]
    slots = [tones_n8_children]
}

tones_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

tones_n8_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = tones_n8_a_tone_v
}

tones_n8_a_tone_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}

tones_n8_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Absent=warn, Open=ok, Closed=error, *=neutral"
}

tones_n8_children : SlotFill {
    slot = "children"
    content = [tones_n8_text]
}

tones_n8_text : Body {
    form = TextRuns
    runs = tones_n8_runs
}

tones_n8_runs : TextRuns {
    runs = [tones_n8_r0]
}

tones_n8_r0 : Run {
    form = Binding
    binding = tones_n8_r0_v
}

tones_n8_r0_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}
