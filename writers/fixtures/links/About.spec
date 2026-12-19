spec 0.1

package links

use ui::{Argument, Body, Call, Component, Run, SlotFill, TextRuns}

# A page below the site's root directory that links back to a page of the site and an anchor of it.
about : Component {
    symbol = "About"
    body = about_n0
}

about_n0 : Body {
    form = Call
    call = about_n0_call
}

about_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [about_n0_a_id]
    slots = [about_n0_children]
}

about_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "about"
}

about_n0_children : SlotFill {
    slot = "children"
    content = [about_n1, about_n2]
}

about_n1 : Body {
    form = Call
    call = about_n1_call
}

about_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [about_n1_a_id]
    slots = [about_n1_children]
}

about_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

about_n1_children : SlotFill {
    slot = "children"
    content = [about_n1_text]
}

about_n1_text : Body {
    form = TextRuns
    runs = about_n1_runs
}

about_n1_runs : TextRuns {
    runs = [about_n1_r0]
}

about_n1_r0 : Run {
    form = Literal
    literal = "About"
}

about_n2 : Body {
    form = Call
    call = about_n2_call
}

about_n2_call : Call {
    component = ui::kit::kitTextLink
    arguments = [about_n2_a_id, about_n2_a_href]
    slots = [about_n2_children]
}

about_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "back"
}

about_n2_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "links.html#links.issues"
}

about_n2_children : SlotFill {
    slot = "children"
    content = [about_n2_text]
}

about_n2_text : Body {
    form = TextRuns
    runs = about_n2_runs
}

about_n2_runs : TextRuns {
    runs = [about_n2_r0]
}

about_n2_r0 : Run {
    form = Literal
    literal = "Back to the issues"
}
