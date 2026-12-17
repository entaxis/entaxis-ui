spec 0.1

# A synthetic page for the writer ui-web and its browser test
# (writers/ui-web/tests/trace.rs and tests/browser): the trace of a session,
# as a stepper reads it from its service. Its entry takes its title and the
# number of lines it reads from the page's arguments, as the screens of a
# stepper take `title: Text`. It reads the lines with two query parameters,
# `limit` from the page and `initial` a constant of the use. No field of a
# trace line identifies it, since step 0 is the initial line of every
# instance, so the list is keyed by position (.model/ir.spec, RepeatKey).
# Hand-written IR of the writer's tests, no reader output.

use ui::{Argument, Binding, Body, Component, Element, HttpRoutePlan, HttpUse, Page, Parameter, Query, Repeat, Run, Semantics, TextRuns}

tracePage : Page {
    file = "trace.html"
    title = "Session trace"
    entry = trace
    arguments = [tracePage_title, tracePage_limit]
}

tracePage_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Session trace"
}

tracePage_limit : Argument {
    parameter = "limit"
    form = Binding
    value = tracePage_limit_v
}

tracePage_limit_v : Binding {
    expression = "50"
}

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
    form = Element
    element = trace_n0_el
}

trace_n0_el : Element {
    id = "trace"
    kind = Column
    children = [trace_n1, trace_note, trace_n2]
}

trace_note : Body {
    form = Element
    element = trace_note_el
}

trace_note_el : Element {
    id = "note"
    kind = Text
    text = trace_note_runs
}

trace_note_runs : TextRuns {
    runs = [trace_note_r0, trace_note_r1, trace_note_r2]
}

trace_note_r0 : Run {
    form = Literal
    literal = "The last "
}

trace_note_r1 : Run {
    form = Binding
    binding = trace_note_r1_v
}

trace_note_r1_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

trace_note_r2 : Run {
    form = Literal
    literal = " steps"
}

trace_n1 : Body {
    form = Element
    element = trace_n1_el
}

trace_n1_el : Element {
    id = "title"
    kind = Text
    text = trace_n1_runs
    semantics = trace_n1_sem
}

trace_n1_sem : Semantics {
    role = Heading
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
    form = Query
    query = trace_n2_query
}

trace_n2_query : Query {
    source = traceLines
    arguments = [trace_n2_a_limit]
    as = "session"
    body = trace_n3
}

trace_n2_a_limit : Argument {
    parameter = "limit"
    form = Binding
    value = trace_n2_a_limit_v
}

trace_n2_a_limit_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

trace_n3 : Body {
    form = Element
    element = trace_n3_el
}

trace_n3_el : Element {
    id = "lines"
    kind = Column
    semantics = trace_n3_sem
    children = [trace_n4]
}

trace_n3_sem : Semantics {
    role = Collection
    control = Collection
    label = trace_n3_label
}

trace_n3_label : TextRuns {
    runs = [trace_n3_label_r0]
}

trace_n3_label_r0 : Run {
    form = Literal
    literal = "Trace"
}

trace_n4 : Body {
    form = Repeat
    repeat = trace_n4_repeat
}

trace_n4_repeat : Repeat {
    collection = trace_n4_of
    item = "line"
    keyBy = Index
    body = trace_n5
}

trace_n4_of : Binding {
    expression = "session.data"
    resultType = "List"
    dependencies = ["session.data"]
}

trace_n5 : Body {
    form = Element
    element = trace_n5_el
}

trace_n5_el : Element {
    id = "line"
    kind = Text
    text = trace_n5_runs
}

trace_n5_runs : TextRuns {
    runs = [trace_n5_r0, trace_n5_r1, trace_n5_r2, trace_n5_r3, trace_n5_r4, trace_n5_r5]
}

trace_n5_r0 : Run {
    form = Literal
    literal = "Step "
}

trace_n5_r1 : Run {
    form = Binding
    binding = trace_n5_r1_v
}

trace_n5_r1_v : Binding {
    expression = "line.step"
    dependencies = ["line.step"]
}

trace_n5_r2 : Run {
    form = Literal
    literal = ": "
}

trace_n5_r3 : Run {
    form = Binding
    binding = trace_n5_r3_v
}

trace_n5_r3_v : Binding {
    expression = "line.instance"
    dependencies = ["line.instance"]
}

trace_n5_r4 : Run {
    form = Literal
    literal = " "
}

trace_n5_r5 : Run {
    form = Binding
    binding = trace_n5_r5_v
}

trace_n5_r5_v : Binding {
    expression = "line.outcome"
    dependencies = ["line.outcome"]
}

traceLinesRoute : HttpRoutePlan {
    name = "lines"
    method = "GET"
    path = "api/trace"
    queryParameters = [traceLinesRoute_limit, traceLinesRoute_initial]
}

traceLinesRoute_limit : Parameter {
    name = "limit"
    valueType = "Natural"
}

traceLinesRoute_initial : Parameter {
    name = "initial"
    valueType = "Bool"
}

traceLines : HttpUse {
    name = "lines"
    query = true
    fields = ["limit"]
    opening = false
    route = traceLinesRoute
    answer = "List<ui::TraceLine>"
    refresh = 2s
    queryArguments = [traceLines_limit, traceLines_initial]
}

traceLines_limit : Argument {
    parameter = "limit"
    form = Binding
    value = traceLines_limit_v
}

traceLines_limit_v : Binding {
    expression = "limit"
    dependencies = ["limit"]
}

traceLines_initial : Argument {
    parameter = "initial"
    form = Binding
    value = traceLines_initial_v
}

traceLines_initial_v : Binding {
    expression = "true"
}
