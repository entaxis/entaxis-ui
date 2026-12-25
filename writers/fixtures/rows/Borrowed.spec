spec 0.1

package rows

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The loans of a synthetic library as rows; each shows its title, its reader and its state, and opens to its identifier and its note.
borrowed : Component {
    symbol = "Borrowed"
    parameters = [borrowed_p_loans]
    body = borrowed_n0
}

borrowed_p_loans : Parameter {
    name = "loans"
    valueType = "List<library::Loan>"
}

borrowed_n0 : Body {
    form = Call
    call = borrowed_n0_call
}

borrowed_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [borrowed_n0_a_id]
    slots = [borrowed_n0_children]
}

borrowed_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "site"
}

borrowed_n0_children : SlotFill {
    slot = "children"
    content = [borrowed_n1]
}

borrowed_n1 : Body {
    form = Call
    call = borrowed_n1_call
}

borrowed_n1_call : Call {
    component = ui::kit::kitPageMain
    arguments = [borrowed_n1_a_id]
    slots = [borrowed_n1_children]
}

borrowed_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

borrowed_n1_children : SlotFill {
    slot = "children"
    content = [borrowed_n2, borrowed_n3]
}

borrowed_n2 : Body {
    form = Call
    call = borrowed_n2_call
}

borrowed_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [borrowed_n2_a_id]
    slots = [borrowed_n2_children]
}

borrowed_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

borrowed_n2_children : SlotFill {
    slot = "children"
    content = [borrowed_n2_text]
}

borrowed_n2_text : Body {
    form = TextRuns
    runs = borrowed_n2_runs
}

borrowed_n2_runs : TextRuns {
    runs = [borrowed_n2_r0]
}

borrowed_n2_r0 : Run {
    form = Literal
    literal = "Borrowed books"
}

borrowed_n3 : Body {
    form = Call
    call = borrowed_n3_call
}

borrowed_n3_call : Call {
    component = ui::kit::kitPanel
    arguments = [borrowed_n3_a_id]
    slots = [borrowed_n3_children]
}

borrowed_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "loans"
}

borrowed_n3_children : SlotFill {
    slot = "children"
    content = [borrowed_n4, borrowed_n14]
}

borrowed_n4 : Body {
    form = Call
    call = borrowed_n4_call
}

borrowed_n4_call : Call {
    component = ui::kit::kitRowList
    arguments = [borrowed_n4_a_id, borrowed_n4_a_label]
    slots = [borrowed_n4_children]
}

borrowed_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rows"
}

borrowed_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Loans"
}

borrowed_n4_children : SlotFill {
    slot = "children"
    content = [borrowed_n5]
}

borrowed_n5 : Body {
    form = Repeat
    repeat = borrowed_n5_repeat
}

borrowed_n5_repeat : Repeat {
    collection = borrowed_n5_of
    item = "l"
    key = borrowed_key_g
    body = borrowed_n6
}

borrowed_n5_of : Binding {
    expression = "loans"
    resultType = "List"
    dependencies = ["loans"]
}

borrowed_key_g : Binding {
    expression = "l.id"
    dependencies = ["l.id"]
}

borrowed_n6 : Body {
    form = Call
    call = borrowed_n6_call
}

borrowed_n6_call : Call {
    component = ui::kit::kitOpenRow
    arguments = [borrowed_n6_a_id]
    slots = [borrowed_n6_children]
}

borrowed_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "loan"
}

borrowed_n6_children : SlotFill {
    slot = "children"
    content = [borrowed_n7, borrowed_n11, borrowed_n12]
}

borrowed_n7 : Body {
    form = Call
    call = borrowed_n7_call
}

borrowed_n7_call : Call {
    component = ui::kit::kitRowHead
    arguments = [borrowed_n7_a_id]
    slots = [borrowed_n7_children]
}

borrowed_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

borrowed_n7_children : SlotFill {
    slot = "children"
    content = [borrowed_n8, borrowed_n9, borrowed_n10]
}

borrowed_n8 : Body {
    form = Call
    call = borrowed_n8_call
}

borrowed_n8_call : Call {
    component = ui::kit::kitParagraph
    arguments = [borrowed_n8_a_id]
    slots = [borrowed_n8_children]
}

borrowed_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

borrowed_n8_children : SlotFill {
    slot = "children"
    content = [borrowed_n8_text]
}

borrowed_n8_text : Body {
    form = TextRuns
    runs = borrowed_n8_runs
}

borrowed_n8_runs : TextRuns {
    runs = [borrowed_n8_r0]
}

borrowed_n8_r0 : Run {
    form = Binding
    binding = borrowed_n8_r0_v
}

borrowed_n8_r0_v : Binding {
    expression = "l.title"
    dependencies = ["l.title"]
}

borrowed_n9 : Body {
    form = Call
    call = borrowed_n9_call
}

borrowed_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [borrowed_n9_a_id]
    slots = [borrowed_n9_children]
}

borrowed_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "reader"
}

borrowed_n9_children : SlotFill {
    slot = "children"
    content = [borrowed_n9_text]
}

borrowed_n9_text : Body {
    form = TextRuns
    runs = borrowed_n9_runs
}

borrowed_n9_runs : TextRuns {
    runs = [borrowed_n9_r0]
}

borrowed_n9_r0 : Run {
    form = Binding
    binding = borrowed_n9_r0_v
}

borrowed_n9_r0_v : Binding {
    expression = "l.reader"
    dependencies = ["l.reader"]
}

borrowed_n10 : Body {
    form = Call
    call = borrowed_n10_call
}

borrowed_n10_call : Call {
    component = ui::kit::kitBadge
    arguments = [borrowed_n10_a_id, borrowed_n10_a_tone, borrowed_n10_a_tones]
    slots = [borrowed_n10_children]
}

borrowed_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

borrowed_n10_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = borrowed_n10_a_tone_v
}

borrowed_n10_a_tone_v : Binding {
    expression = "l.state"
    dependencies = ["l.state"]
}

borrowed_n10_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Late=error, Due=warn, *=ok"
}

borrowed_n10_children : SlotFill {
    slot = "children"
    content = [borrowed_n10_text]
}

borrowed_n10_text : Body {
    form = TextRuns
    runs = borrowed_n10_runs
}

borrowed_n10_runs : TextRuns {
    runs = [borrowed_n10_r0]
}

borrowed_n10_r0 : Run {
    form = Binding
    binding = borrowed_n10_r0_v
}

borrowed_n10_r0_v : Binding {
    expression = "l.state"
    dependencies = ["l.state"]
}

borrowed_n11 : Body {
    form = Call
    call = borrowed_n11_call
}

borrowed_n11_call : Call {
    component = ui::kit::kitParagraph
    arguments = [borrowed_n11_a_id]
    slots = [borrowed_n11_children]
}

borrowed_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

borrowed_n11_children : SlotFill {
    slot = "children"
    content = [borrowed_n11_text]
}

borrowed_n11_text : Body {
    form = TextRuns
    runs = borrowed_n11_runs
}

borrowed_n11_runs : TextRuns {
    runs = [borrowed_n11_r0, borrowed_n11_r1]
}

borrowed_n11_r0 : Run {
    form = Literal
    literal = "Kept as "
}

borrowed_n11_r1 : Run {
    form = Binding
    binding = borrowed_n11_r1_v
}

borrowed_n11_r1_v : Binding {
    expression = "l.id"
    dependencies = ["l.id"]
}

borrowed_n12 : Body {
    form = Choose
    choose = borrowed_n12_choose
}

borrowed_n12_choose : Choose {
    predicate = borrowed_n12_test
    thenBody = borrowed_n13
}

borrowed_n12_test : Binding {
    expression = "l.note != \"\""
    resultType = "Bool"
    dependencies = ["l.note"]
}

borrowed_n13 : Body {
    form = Call
    call = borrowed_n13_call
}

borrowed_n13_call : Call {
    component = ui::kit::kitParagraph
    arguments = [borrowed_n13_a_id]
    slots = [borrowed_n13_children]
}

borrowed_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

borrowed_n13_children : SlotFill {
    slot = "children"
    content = [borrowed_n13_text]
}

borrowed_n13_text : Body {
    form = TextRuns
    runs = borrowed_n13_runs
}

borrowed_n13_runs : TextRuns {
    runs = [borrowed_n13_r0]
}

borrowed_n13_r0 : Run {
    form = Binding
    binding = borrowed_n13_r0_v
}

borrowed_n13_r0_v : Binding {
    expression = "l.note"
    dependencies = ["l.note"]
}

borrowed_n14 : Body {
    form = Call
    call = borrowed_n14_call
}

borrowed_n14_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [borrowed_n14_a_id, borrowed_n14_a_label, borrowed_n14_a_opened]
    slots = [borrowed_n14_children]
}

borrowed_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "help"
}

borrowed_n14_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "How a loan ends"
}

borrowed_n14_a_opened : Argument {
    parameter = "opened"
    form = Binding
    value = borrowed_n14_a_opened_v
}

borrowed_n14_a_opened_v : Binding {
    expression = "true"
}

borrowed_n14_children : SlotFill {
    slot = "children"
    content = [borrowed_n15]
}

borrowed_n15 : Body {
    form = Call
    call = borrowed_n15_call
}

borrowed_n15_call : Call {
    component = ui::kit::kitParagraph
    arguments = [borrowed_n15_a_id]
    slots = [borrowed_n15_children]
}

borrowed_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "back"
}

borrowed_n15_children : SlotFill {
    slot = "children"
    content = [borrowed_n15_text]
}

borrowed_n15_text : Body {
    form = TextRuns
    runs = borrowed_n15_runs
}

borrowed_n15_runs : TextRuns {
    runs = [borrowed_n15_r0]
}

borrowed_n15_r0 : Run {
    form = Literal
    literal = "The reader brings the book back to the desk."
}
