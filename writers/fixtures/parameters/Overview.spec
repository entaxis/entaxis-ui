spec 0.1

package parameters

use ui::{Argument, Body, Call, Component, Run, SlotFill, TextRuns}

# A page of two sections and a footer; it takes no parameters.
overview : Component {
    symbol = "Overview"
    body = overview_n0
}

overview_n0 : Body {
    form = Call
    call = overview_n0_call
}

overview_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [overview_n0_a_id]
    slots = [overview_n0_children]
}

overview_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "overview"
}

overview_n0_children : SlotFill {
    slot = "children"
    content = [overview_n1, overview_n2, overview_n3, overview_n4]
}

overview_n1 : Body {
    form = Call
    call = overview_n1_call
}

overview_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [overview_n1_a_id]
    slots = [overview_n1_children]
}

overview_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

overview_n1_children : SlotFill {
    slot = "children"
    content = [overview_n1_text]
}

overview_n1_text : Body {
    form = TextRuns
    runs = overview_n1_runs
}

overview_n1_runs : TextRuns {
    runs = [overview_n1_r0]
}

overview_n1_r0 : Run {
    form = Literal
    literal = "Overview"
}

overview_n2 : Body {
    form = Call
    call = overview_n2_call
}

overview_n2_call : Call {
    component = section
    arguments = [overview_n2_a_title]
}

overview_n2_a_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Types"
}

overview_n3 : Body {
    form = Call
    call = overview_n3_call
}

overview_n3_call : Call {
    component = section
    arguments = [overview_n3_a_title]
}

overview_n3_a_title : Argument {
    parameter = "title"
    form = Literal
    literal = "Machines"
}

overview_n4 : Body {
    form = Call
    call = overview_n4_call
}

overview_n4_call : Call {
    component = footer
}
