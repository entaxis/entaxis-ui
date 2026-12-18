spec 0.1

package run

use ui::{Argument, Binding, Body, Call, Component, Parameter, Run, SlotFill, TextRuns}

# Two actors in one page, each with its own read and form, both sent to the one program run the page holds, so a post of one shows in the other.
actors : Component {
    symbol = "Actors"
    parameters = [actors_p_title]
    body = actors_n0
}

actors_p_title : Parameter {
    name = "title"
    valueType = "Text"
    default = "Actors"
}

actors_n0 : Body {
    form = Call
    call = actors_n0_call
}

actors_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [actors_n0_a_id]
    slots = [actors_n0_children]
}

actors_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "actors"
}

actors_n0_children : SlotFill {
    slot = "children"
    content = [actors_n1, actors_n2, actors_n3]
}

actors_n1 : Body {
    form = Call
    call = actors_n1_call
}

actors_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [actors_n1_a_id]
    slots = [actors_n1_children]
}

actors_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

actors_n1_children : SlotFill {
    slot = "children"
    content = [actors_n1_text]
}

actors_n1_text : Body {
    form = TextRuns
    runs = actors_n1_runs
}

actors_n1_runs : TextRuns {
    runs = [actors_n1_r0]
}

actors_n1_r0 : Run {
    form = Binding
    binding = actors_n1_r0_v
}

actors_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

actors_n2 : Body {
    form = Call
    call = actors_n2_call
}

actors_n2_call : Call {
    component = actor
    arguments = [actors_n2_a_id, actors_n2_a_name]
}

actors_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "actor-a"
}

actors_n2_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "Actor A"
}

actors_n3 : Body {
    form = Call
    call = actors_n3_call
}

actors_n3_call : Call {
    component = actor
    arguments = [actors_n3_a_id, actors_n3_a_name]
}

actors_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "actor-b"
}

actors_n3_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "Actor B"
}
