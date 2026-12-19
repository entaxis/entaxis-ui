spec 0.1

package records

use ui::{Argument, Binding, Body, Call, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The gaps with whether each is ready, a derived field; the reader reads the screen, and the writer refuses its page, since no evaluated state of the model reaches it.
ready : Component {
    symbol = "Ready"
    parameters = [ready_p_gaps]
    body = ready_n0
}

ready_p_gaps : Parameter {
    name = "gaps"
    valueType = "List<gov::Gap>"
}

ready_n0 : Body {
    form = Call
    call = ready_n0_call
}

ready_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [ready_n0_a_id]
    slots = [ready_n0_children]
}

ready_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "ready"
}

ready_n0_children : SlotFill {
    slot = "children"
    content = [ready_n1]
}

ready_n1 : Body {
    form = Repeat
    repeat = ready_n1_repeat
}

ready_n1_repeat : Repeat {
    collection = ready_n1_of
    item = "g"
    key = ready_n2_key
    body = ready_n2
}

ready_n1_of : Binding {
    expression = "gaps"
    resultType = "List"
    dependencies = ["gaps"]
}

ready_n2_key : Binding {
    expression = "g.id"
    dependencies = ["g.id"]
}

ready_n2 : Body {
    form = Call
    call = ready_n2_call
}

ready_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [ready_n2_a_id]
    slots = [ready_n2_children]
}

ready_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gap"
}

ready_n2_children : SlotFill {
    slot = "children"
    content = [ready_n2_text]
}

ready_n2_text : Body {
    form = TextRuns
    runs = ready_n2_runs
}

ready_n2_runs : TextRuns {
    runs = [ready_n2_r0, ready_n2_r1, ready_n2_r2]
}

ready_n2_r0 : Run {
    form = Binding
    binding = ready_n2_r0_v
}

ready_n2_r0_v : Binding {
    expression = "g.title"
    dependencies = ["g.title"]
}

ready_n2_r1 : Run {
    form = Literal
    literal = " is ready: "
}

ready_n2_r2 : Run {
    form = Binding
    binding = ready_n2_r2_v
}

ready_n2_r2_v : Binding {
    expression = "g.ready"
    dependencies = ["g.ready"]
}
