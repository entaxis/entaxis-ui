spec 0.1

package parameters

use ui::{Argument, Body, Call, Component, Run, SlotFill, TextRuns}

footer : Component {
    symbol = "Footer"
    body = footer_n0
}

footer_n0 : Body {
    form = Call
    call = footer_n0_call
}

footer_n0_call : Call {
    component = ui::kit::kitParagraph
    arguments = [footer_n0_a_id]
    slots = [footer_n0_children]
}

footer_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "footer"
}

footer_n0_children : SlotFill {
    slot = "children"
    content = [footer_n0_text]
}

footer_n0_text : Body {
    form = TextRuns
    runs = footer_n0_runs
}

footer_n0_runs : TextRuns {
    runs = [footer_n0_r0]
}

footer_n0_r0 : Run {
    form = Literal
    literal = "Read only"
}
