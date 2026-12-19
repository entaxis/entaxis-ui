spec 0.1

package records

use ui::{Argument, Binding, Body, Call, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# A board read from a model's records; its title, its lead and its first milestone through references, the totals of two lists, each milestone with the gaps it needs and its plan (a number, a duration, a decimal and a Boolean), and every gap as a row of chosen columns, its owner read through a reference.
board : Component {
    symbol = "Board"
    parameters = [board_p_board, board_p_milestones, board_p_gaps]
    body = board_n0
}

board_p_board : Parameter {
    name = "board"
    valueType = "gov::Board"
}

board_p_milestones : Parameter {
    name = "milestones"
    valueType = "List<gov::Milestone>"
}

board_p_gaps : Parameter {
    name = "gaps"
    valueType = "List<gov::Gap>"
}

board_n0 : Body {
    form = Call
    call = board_n0_call
}

board_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [board_n0_a_id]
    slots = [board_n0_children]
}

board_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "board"
}

board_n0_children : SlotFill {
    slot = "children"
    content = [board_n1, board_n2, board_n3, board_n4, board_n12]
}

board_n1 : Body {
    form = Call
    call = board_n1_call
}

board_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [board_n1_a_id]
    slots = [board_n1_children]
}

board_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

board_n1_children : SlotFill {
    slot = "children"
    content = [board_n1_text]
}

board_n1_text : Body {
    form = TextRuns
    runs = board_n1_runs
}

board_n1_runs : TextRuns {
    runs = [board_n1_r0]
}

board_n1_r0 : Run {
    form = Binding
    binding = board_n1_r0_v
}

board_n1_r0_v : Binding {
    expression = "board.title"
    dependencies = ["board.title"]
}

board_n2 : Body {
    form = Call
    call = board_n2_call
}

board_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [board_n2_a_id]
    slots = [board_n2_children]
}

board_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lead"
}

board_n2_children : SlotFill {
    slot = "children"
    content = [board_n2_text]
}

board_n2_text : Body {
    form = TextRuns
    runs = board_n2_runs
}

board_n2_runs : TextRuns {
    runs = [board_n2_r0, board_n2_r1, board_n2_r2, board_n2_r3]
}

board_n2_r0 : Run {
    form = Literal
    literal = "Led by "
}

board_n2_r1 : Run {
    form = Binding
    binding = board_n2_r1_v
}

board_n2_r1_v : Binding {
    expression = "board.lead.name"
    dependencies = ["board.lead.name"]
}

board_n2_r2 : Run {
    form = Literal
    literal = ", first "
}

board_n2_r3 : Run {
    form = Binding
    binding = board_n2_r3_v
}

board_n2_r3_v : Binding {
    expression = "board.first.title"
    dependencies = ["board.first.title"]
}

board_n3 : Body {
    form = Call
    call = board_n3_call
}

board_n3_call : Call {
    component = ui::kit::kitParagraph
    arguments = [board_n3_a_id]
    slots = [board_n3_children]
}

board_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "totals"
}

board_n3_children : SlotFill {
    slot = "children"
    content = [board_n3_text]
}

board_n3_text : Body {
    form = TextRuns
    runs = board_n3_runs
}

board_n3_runs : TextRuns {
    runs = [board_n3_r0, board_n3_r1, board_n3_r2, board_n3_r3]
}

board_n3_r0 : Run {
    form = Literal
    literal = "Gaps: "
}

board_n3_r1 : Run {
    form = Binding
    binding = board_n3_r1_v
}

board_n3_r1_v : Binding {
    expression = "count(gaps)"
    dependencies = ["gaps"]
}

board_n3_r2 : Run {
    form = Literal
    literal = ", milestones: "
}

board_n3_r3 : Run {
    form = Binding
    binding = board_n3_r3_v
}

board_n3_r3_v : Binding {
    expression = "count(milestones)"
    dependencies = ["milestones"]
}

board_n4 : Body {
    form = Repeat
    repeat = board_n4_repeat
}

board_n4_repeat : Repeat {
    collection = board_n4_of
    item = "m"
    key = board_n5_key
    body = board_n5
}

board_n4_of : Binding {
    expression = "milestones"
    resultType = "List"
    dependencies = ["milestones"]
}

board_n5_key : Binding {
    expression = "m.id"
    dependencies = ["m.id"]
}

board_n5 : Body {
    form = Call
    call = board_n5_call
}

board_n5_call : Call {
    component = ui::kit::kitStatTile
    arguments = [board_n5_a_id]
    slots = [board_n5_children]
}

board_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "milestone"
}

board_n5_children : SlotFill {
    slot = "children"
    content = [board_n6, board_n7, board_n8, board_n9]
}

board_n6 : Body {
    form = Call
    call = board_n6_call
}

board_n6_call : Call {
    component = ui::kit::kitLabel
    arguments = [board_n6_a_id]
    slots = [board_n6_children]
}

board_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

board_n6_children : SlotFill {
    slot = "children"
    content = [board_n6_text]
}

board_n6_text : Body {
    form = TextRuns
    runs = board_n6_runs
}

board_n6_runs : TextRuns {
    runs = [board_n6_r0]
}

board_n6_r0 : Run {
    form = Binding
    binding = board_n6_r0_v
}

board_n6_r0_v : Binding {
    expression = "m.title"
    dependencies = ["m.title"]
}

board_n7 : Body {
    form = Call
    call = board_n7_call
}

board_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [board_n7_a_id]
    slots = [board_n7_children]
}

board_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needs"
}

board_n7_children : SlotFill {
    slot = "children"
    content = [board_n7_text]
}

board_n7_text : Body {
    form = TextRuns
    runs = board_n7_runs
}

board_n7_runs : TextRuns {
    runs = [board_n7_r0, board_n7_r1]
}

board_n7_r0 : Run {
    form = Literal
    literal = "Gaps needed: "
}

board_n7_r1 : Run {
    form = Binding
    binding = board_n7_r1_v
}

board_n7_r1_v : Binding {
    expression = "count(m.needs)"
    dependencies = ["m.needs"]
}

board_n8 : Body {
    form = Call
    call = board_n8_call
}

board_n8_call : Call {
    component = ui::kit::kitParagraph
    arguments = [board_n8_a_id]
    slots = [board_n8_children]
}

board_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "plan"
}

board_n8_children : SlotFill {
    slot = "children"
    content = [board_n8_text]
}

board_n8_text : Body {
    form = TextRuns
    runs = board_n8_runs
}

board_n8_runs : TextRuns {
    runs = [board_n8_r0, board_n8_r1, board_n8_r2, board_n8_r3, board_n8_r4, board_n8_r5, board_n8_r6]
}

board_n8_r0 : Run {
    form = Binding
    binding = board_n8_r0_v
}

board_n8_r0_v : Binding {
    expression = "m.tasks"
    dependencies = ["m.tasks"]
}

board_n8_r1 : Run {
    form = Literal
    literal = " tasks in "
}

board_n8_r2 : Run {
    form = Binding
    binding = board_n8_r2_v
}

board_n8_r2_v : Binding {
    expression = "m.window"
    dependencies = ["m.window"]
}

board_n8_r3 : Run {
    form = Literal
    literal = ", share "
}

board_n8_r4 : Run {
    form = Binding
    binding = board_n8_r4_v
}

board_n8_r4_v : Binding {
    expression = "m.share"
    dependencies = ["m.share"]
}

board_n8_r5 : Run {
    form = Literal
    literal = ", fixed: "
}

board_n8_r6 : Run {
    form = Binding
    binding = board_n8_r6_v
}

board_n8_r6_v : Binding {
    expression = "m.fixed"
    dependencies = ["m.fixed"]
}

board_n9 : Body {
    form = Call
    call = board_n9_call
}

board_n9_call : Call {
    component = ui::kit::kitBulletList
    arguments = [board_n9_a_id]
    slots = [board_n9_children]
}

board_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needed"
}

board_n9_children : SlotFill {
    slot = "children"
    content = [board_n10]
}

board_n10 : Body {
    form = Repeat
    repeat = board_n10_repeat
}

board_n10_repeat : Repeat {
    collection = board_n10_of
    item = "n"
    key = board_n11_key
    body = board_n11
}

board_n10_of : Binding {
    expression = "m.needs"
    resultType = "List"
    dependencies = ["m.needs"]
}

board_n11_key : Binding {
    expression = "n.id"
    dependencies = ["n.id"]
}

board_n11 : Body {
    form = Call
    call = board_n11_call
}

board_n11_call : Call {
    component = ui::kit::kitItem
    arguments = [board_n11_a_id]
    slots = [board_n11_children]
}

board_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gap"
}

board_n11_children : SlotFill {
    slot = "children"
    content = [board_n11_text]
}

board_n11_text : Body {
    form = TextRuns
    runs = board_n11_runs
}

board_n11_runs : TextRuns {
    runs = [board_n11_r0]
}

board_n11_r0 : Run {
    form = Binding
    binding = board_n11_r0_v
}

board_n11_r0_v : Binding {
    expression = "n.title"
    dependencies = ["n.title"]
}

board_n12 : Body {
    form = Call
    call = board_n12_call
}

board_n12_call : Call {
    component = ui::kit::kitDataTable
    arguments = [board_n12_a_id]
    slots = [board_n12_children]
}

board_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gaps"
}

board_n12_children : SlotFill {
    slot = "children"
    content = [board_n13, board_n14, board_n20]
}

board_n13 : Body {
    form = Call
    call = board_n13_call
}

board_n13_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [board_n13_a_id]
    slots = [board_n13_children]
}

board_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

board_n13_children : SlotFill {
    slot = "children"
    content = [board_n13_text]
}

board_n13_text : Body {
    form = TextRuns
    runs = board_n13_runs
}

board_n13_runs : TextRuns {
    runs = [board_n13_r0]
}

board_n13_r0 : Run {
    form = Literal
    literal = "Gaps"
}

board_n14 : Body {
    form = Element
    element = board_n14_el
}

board_n14_el : Element {
    id = "head"
    kind = TableRow
    children = [board_n15, board_n16, board_n17, board_n18, board_n19]
}

board_n15 : Body {
    form = Call
    call = board_n15_call
}

board_n15_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [board_n15_a_id]
    slots = [board_n15_children]
}

board_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

board_n15_children : SlotFill {
    slot = "children"
    content = [board_n15_text]
}

board_n15_text : Body {
    form = TextRuns
    runs = board_n15_runs
}

board_n15_runs : TextRuns {
    runs = [board_n15_r0]
}

board_n15_r0 : Run {
    form = Literal
    literal = "Gap"
}

board_n16 : Body {
    form = Call
    call = board_n16_call
}

board_n16_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [board_n16_a_id]
    slots = [board_n16_children]
}

board_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

board_n16_children : SlotFill {
    slot = "children"
    content = [board_n16_text]
}

board_n16_text : Body {
    form = TextRuns
    runs = board_n16_runs
}

board_n16_runs : TextRuns {
    runs = [board_n16_r0]
}

board_n16_r0 : Run {
    form = Literal
    literal = "Status"
}

board_n17 : Body {
    form = Call
    call = board_n17_call
}

board_n17_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [board_n17_a_id]
    slots = [board_n17_children]
}

board_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "owner"
}

board_n17_children : SlotFill {
    slot = "children"
    content = [board_n17_text]
}

board_n17_text : Body {
    form = TextRuns
    runs = board_n17_runs
}

board_n17_runs : TextRuns {
    runs = [board_n17_r0]
}

board_n17_r0 : Run {
    form = Literal
    literal = "Owner"
}

board_n18 : Body {
    form = Call
    call = board_n18_call
}

board_n18_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [board_n18_a_id]
    slots = [board_n18_children]
}

board_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needs"
}

board_n18_children : SlotFill {
    slot = "children"
    content = [board_n18_text]
}

board_n18_text : Body {
    form = TextRuns
    runs = board_n18_runs
}

board_n18_runs : TextRuns {
    runs = [board_n18_r0]
}

board_n18_r0 : Run {
    form = Literal
    literal = "Needs"
}

board_n19 : Body {
    form = Call
    call = board_n19_call
}

board_n19_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [board_n19_a_id]
    slots = [board_n19_children]
}

board_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

board_n19_children : SlotFill {
    slot = "children"
    content = [board_n19_text]
}

board_n19_text : Body {
    form = TextRuns
    runs = board_n19_runs
}

board_n19_runs : TextRuns {
    runs = [board_n19_r0]
}

board_n19_r0 : Run {
    form = Literal
    literal = "Note"
}

board_n20 : Body {
    form = Repeat
    repeat = board_n20_repeat
}

board_n20_repeat : Repeat {
    collection = board_n20_of
    item = "g"
    key = board_n21_key
    body = board_n21
}

board_n20_of : Binding {
    expression = "gaps"
    resultType = "List"
    dependencies = ["gaps"]
}

board_n21_key : Binding {
    expression = "g.id"
    dependencies = ["g.id"]
}

board_n21 : Body {
    form = Element
    element = board_n21_el
}

board_n21_el : Element {
    id = "gap"
    kind = TableRow
    children = [board_n22, board_n23, board_n24, board_n25, board_n26]
}

board_n22 : Body {
    form = Call
    call = board_n22_call
}

board_n22_call : Call {
    component = ui::kit::kitTableCell
    arguments = [board_n22_a_id]
    slots = [board_n22_children]
}

board_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

board_n22_children : SlotFill {
    slot = "children"
    content = [board_n22_text]
}

board_n22_text : Body {
    form = TextRuns
    runs = board_n22_runs
}

board_n22_runs : TextRuns {
    runs = [board_n22_r0]
}

board_n22_r0 : Run {
    form = Binding
    binding = board_n22_r0_v
}

board_n22_r0_v : Binding {
    expression = "g.title"
    dependencies = ["g.title"]
}

board_n23 : Body {
    form = Call
    call = board_n23_call
}

board_n23_call : Call {
    component = ui::kit::kitTableCell
    arguments = [board_n23_a_id]
    slots = [board_n23_children]
}

board_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "status"
}

board_n23_children : SlotFill {
    slot = "children"
    content = [board_n23_text]
}

board_n23_text : Body {
    form = TextRuns
    runs = board_n23_runs
}

board_n23_runs : TextRuns {
    runs = [board_n23_r0]
}

board_n23_r0 : Run {
    form = Binding
    binding = board_n23_r0_v
}

board_n23_r0_v : Binding {
    expression = "g.status"
    dependencies = ["g.status"]
}

board_n24 : Body {
    form = Call
    call = board_n24_call
}

board_n24_call : Call {
    component = ui::kit::kitTableCell
    arguments = [board_n24_a_id]
    slots = [board_n24_children]
}

board_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "owner"
}

board_n24_children : SlotFill {
    slot = "children"
    content = [board_n24_text]
}

board_n24_text : Body {
    form = TextRuns
    runs = board_n24_runs
}

board_n24_runs : TextRuns {
    runs = [board_n24_r0]
}

board_n24_r0 : Run {
    form = Binding
    binding = board_n24_r0_v
}

board_n24_r0_v : Binding {
    expression = "g.owner.name"
    dependencies = ["g.owner.name"]
}

board_n25 : Body {
    form = Call
    call = board_n25_call
}

board_n25_call : Call {
    component = ui::kit::kitTableCell
    arguments = [board_n25_a_id]
    slots = [board_n25_children]
}

board_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "needs"
}

board_n25_children : SlotFill {
    slot = "children"
    content = [board_n25_text]
}

board_n25_text : Body {
    form = TextRuns
    runs = board_n25_runs
}

board_n25_runs : TextRuns {
    runs = [board_n25_r0]
}

board_n25_r0 : Run {
    form = Binding
    binding = board_n25_r0_v
}

board_n25_r0_v : Binding {
    expression = "count(g.needs)"
    dependencies = ["g.needs"]
}

board_n26 : Body {
    form = Call
    call = board_n26_call
}

board_n26_call : Call {
    component = ui::kit::kitTableCell
    arguments = [board_n26_a_id]
    slots = [board_n26_children]
}

board_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

board_n26_children : SlotFill {
    slot = "children"
    content = [board_n26_text]
}

board_n26_text : Body {
    form = TextRuns
    runs = board_n26_runs
}

board_n26_runs : TextRuns {
    runs = [board_n26_r0]
}

board_n26_r0 : Run {
    form = Binding
    binding = board_n26_r0_v
}

board_n26_r0_v : Binding {
    expression = "g.note"
    dependencies = ["g.note"]
}
