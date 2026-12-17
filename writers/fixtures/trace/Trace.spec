spec 0.1

package trace

use ui::{Argument, Binding, Body, Call, Component, Parameter, Query, Repeat, Run, SlotFill, TextRuns}

# The trace of a session, its last lines read with query parameters; step 0 repeats per instance, so the lines are keyed by position.
trace : Component {
    symbol = "Trace"
    parameters = [trace_p_title, trace_p_limit]
    body = trace_n0
}

trace_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

trace_p_limit : Parameter {
    name = "limit"
    valueType = "Natural"
}

trace_n0 : Body {
    form = Call
    call = trace_n0_call
}

trace_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [trace_n0_a_id]
    slots = [trace_n0_children]
}

trace_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "trace"
}

trace_n0_children : SlotFill {
    slot = "children"
    content = [trace_n1, trace_n2, trace_n3]
}

trace_n1 : Body {
    form = Call
    call = trace_n1_call
}

trace_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [trace_n1_a_id]
    slots = [trace_n1_children]
}

trace_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

trace_n1_children : SlotFill {
    slot = "children"
    content = [trace_n1_text]
}

trace_n1_text : Body {
    form = TextRuns
    runs = trace_n1_runs
}

trace_n1_runs : TextRuns {
    runs = [trace_n1_r0]
}

trace_n1_r0 : Run {
    form = Binding
    binding = trace_n1_r0_v
}

trace_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

trace_n2 : Body {
    form = Call
    call = trace_n2_call
}

trace_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [trace_n2_a_id]
    slots = [trace_n2_children]
}

trace_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

trace_n2_children : SlotFill {
    slot = "children"
    content = [trace_n2_text]
}

trace_n2_text : Body {
    form = TextRuns
    runs = trace_n2_runs
}

trace_n2_runs : TextRuns {
    runs = [trace_n2_r0, trace_n2_r1, trace_n2_r2]
}

trace_n2_r0 : Run {
    form = Literal
    literal = "The last "
}

trace_n2_r1 : Run {
    form = Binding
    binding = trace_n2_r1_v
}

trace_n2_r1_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

trace_n2_r2 : Run {
    form = Literal
    literal = " steps"
}

trace_n3 : Body {
    form = Query
    query = trace_n3_query
}

trace_n3_query : Query {
    source = traceLines
    arguments = [trace_n3_a_limit]
    as = "session"
    body = trace_n4
}

trace_n3_a_limit : Argument {
    parameter = "limit"
    form = Binding
    value = trace_n3_a_limit_v
}

trace_n3_a_limit_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

trace_n4 : Body {
    form = Call
    call = trace_n4_call
}

trace_n4_call : Call {
    component = ui::kit::kitCollection
    arguments = [trace_n4_a_id, trace_n4_a_label]
    slots = [trace_n4_children]
}

trace_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lines"
}

trace_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Trace"
}

trace_n4_children : SlotFill {
    slot = "children"
    content = [trace_n5]
}

trace_n5 : Body {
    form = Repeat
    repeat = trace_n5_repeat
}

trace_n5_repeat : Repeat {
    collection = trace_n5_of
    item = "line"
    keyBy = Index
    body = trace_n6
}

trace_n5_of : Binding {
    expression = "session.data"
    resultType = "List"
    dependencies = ["session.data"]
}

trace_n6 : Body {
    form = Call
    call = trace_n6_call
}

trace_n6_call : Call {
    component = ui::kit::kitParagraph
    arguments = [trace_n6_a_id]
    slots = [trace_n6_children]
}

trace_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

trace_n6_children : SlotFill {
    slot = "children"
    content = [trace_n6_text]
}

trace_n6_text : Body {
    form = TextRuns
    runs = trace_n6_runs
}

trace_n6_runs : TextRuns {
    runs = [trace_n6_r0, trace_n6_r1, trace_n6_r2, trace_n6_r3, trace_n6_r4, trace_n6_r5]
}

trace_n6_r0 : Run {
    form = Literal
    literal = "Step "
}

trace_n6_r1 : Run {
    form = Binding
    binding = trace_n6_r1_v
}

trace_n6_r1_v : Binding {
    expression = "line.step"
    dependencies = ["line.step"]
}

trace_n6_r2 : Run {
    form = Literal
    literal = ": "
}

trace_n6_r3 : Run {
    form = Binding
    binding = trace_n6_r3_v
}

trace_n6_r3_v : Binding {
    expression = "line.instance"
    dependencies = ["line.instance"]
}

trace_n6_r4 : Run {
    form = Literal
    literal = " "
}

trace_n6_r5 : Run {
    form = Binding
    binding = trace_n6_r5_v
}

trace_n6_r5_v : Binding {
    expression = "line.outcome"
    dependencies = ["line.outcome"]
}
