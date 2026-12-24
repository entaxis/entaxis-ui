spec 0.1

package harbour

use ui::{Argument, Body, Call, Component, Element, Run, Semantics, SlotFill, TextRuns}

# How to light a synthetic harbour, a line of code that is wider than the page and a table that its label names.
command : Component {
    symbol = "Command"
    body = command_n0
}

command_n0 : Body {
    form = Call
    call = command_n0_call
}

command_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [command_n0_a_id]
    slots = [command_n0_children]
}

command_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "site"
}

command_n0_children : SlotFill {
    slot = "children"
    content = [command_n1]
}

command_n1 : Body {
    form = Element
    element = command_n1_el
}

command_n1_el : Element {
    id = "main"
    kind = Column
    semantics = command_n1_sem
    children = [command_n2, command_n3, command_n4]
}

command_n1_sem : Semantics {
    role = Main
}

command_n2 : Body {
    form = Call
    call = command_n2_call
}

command_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [command_n2_a_id]
    slots = [command_n2_children]
}

command_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

command_n2_children : SlotFill {
    slot = "children"
    content = [command_n2_text]
}

command_n2_text : Body {
    form = TextRuns
    runs = command_n2_runs
}

command_n2_runs : TextRuns {
    runs = [command_n2_r0]
}

command_n2_r0 : Run {
    form = Literal
    literal = "Harbour"
}

command_n3 : Body {
    form = Call
    call = command_n3_call
}

command_n3_call : Call {
    component = ui::kit::kitCode
    arguments = [command_n3_a_id, command_n3_a_label, command_n3_a_language]
    slots = [command_n3_children]
}

command_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "command"
}

command_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "The command that lights the harbour"
}

command_n3_a_language : Argument {
    parameter = "language"
    form = Literal
    literal = "sh"
}

command_n3_children : SlotFill {
    slot = "children"
    content = [command_n3_text]
}

command_n3_text : Body {
    form = TextRuns
    runs = command_n3_runs
}

command_n3_runs : TextRuns {
    runs = [command_n3_r0]
}

command_n3_r0 : Run {
    form = Literal
    literal = "harbour light --breakwater northern --characteristic occulting-white --range seventeen-miles --from dusk --until dawn --keeper ingeborg-petersen --log lights.txt --repeat every-evening --lamp spare --horn off"
}

command_n4 : Body {
    form = Call
    call = command_n4_call
}

command_n4_call : Call {
    component = ui::kit::kitDataTable
    arguments = [command_n4_a_id, command_n4_a_label]
    slots = [command_n4_children]
}

command_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "options"
}

command_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Options of the command"
}

command_n4_children : SlotFill {
    slot = "children"
    content = [command_n5, command_n8]
}

command_n5 : Body {
    form = Element
    element = command_n5_el
}

command_n5_el : Element {
    id = "head"
    kind = TableRow
    children = [command_n6, command_n7]
}

command_n6 : Body {
    form = Call
    call = command_n6_call
}

command_n6_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [command_n6_a_id]
    slots = [command_n6_children]
}

command_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

command_n6_children : SlotFill {
    slot = "children"
    content = [command_n6_text]
}

command_n6_text : Body {
    form = TextRuns
    runs = command_n6_runs
}

command_n6_runs : TextRuns {
    runs = [command_n6_r0]
}

command_n6_r0 : Run {
    form = Literal
    literal = "Option"
}

command_n7 : Body {
    form = Call
    call = command_n7_call
}

command_n7_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [command_n7_a_id]
    slots = [command_n7_children]
}

command_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "says"
}

command_n7_children : SlotFill {
    slot = "children"
    content = [command_n7_text]
}

command_n7_text : Body {
    form = TextRuns
    runs = command_n7_runs
}

command_n7_runs : TextRuns {
    runs = [command_n7_r0]
}

command_n7_r0 : Run {
    form = Literal
    literal = "What it says"
}

command_n8 : Body {
    form = Element
    element = command_n8_el
}

command_n8_el : Element {
    id = "from"
    kind = TableRow
    children = [command_n9, command_n10]
}

command_n9 : Body {
    form = Call
    call = command_n9_call
}

command_n9_call : Call {
    component = ui::kit::kitTableCell
    arguments = [command_n9_a_id]
    slots = [command_n9_children]
}

command_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

command_n9_children : SlotFill {
    slot = "children"
    content = [command_n9_text]
}

command_n9_text : Body {
    form = TextRuns
    runs = command_n9_runs
}

command_n9_runs : TextRuns {
    runs = [command_n9_r0]
}

command_n9_r0 : Run {
    form = Literal
    literal = "from"
}

command_n10 : Body {
    form = Call
    call = command_n10_call
}

command_n10_call : Call {
    component = ui::kit::kitTableCell
    arguments = [command_n10_a_id]
    slots = [command_n10_children]
}

command_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "says"
}

command_n10_children : SlotFill {
    slot = "children"
    content = [command_n10_text]
}

command_n10_text : Body {
    form = TextRuns
    runs = command_n10_runs
}

command_n10_runs : TextRuns {
    runs = [command_n10_r0]
}

command_n10_r0 : Run {
    form = Literal
    literal = "when the light goes on"
}
