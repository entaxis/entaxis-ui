spec 0.1

package records

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# Every gap with the team that reviews it, a reference a gap may leave absent; the screen asks whether it is there before it reads the name of the team through it.
reviews : Component {
    symbol = "Reviews"
    parameters = [reviews_p_gaps]
    body = reviews_n0
}

reviews_p_gaps : Parameter {
    name = "gaps"
    valueType = "List<gov::Gap>"
}

reviews_n0 : Body {
    form = Call
    call = reviews_n0_call
}

reviews_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [reviews_n0_a_id]
    slots = [reviews_n0_children]
}

reviews_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "reviews"
}

reviews_n0_children : SlotFill {
    slot = "children"
    content = [reviews_n1, reviews_n2]
}

reviews_n1 : Body {
    form = Call
    call = reviews_n1_call
}

reviews_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [reviews_n1_a_id]
    slots = [reviews_n1_children]
}

reviews_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

reviews_n1_children : SlotFill {
    slot = "children"
    content = [reviews_n1_text]
}

reviews_n1_text : Body {
    form = TextRuns
    runs = reviews_n1_runs
}

reviews_n1_runs : TextRuns {
    runs = [reviews_n1_r0]
}

reviews_n1_r0 : Run {
    form = Literal
    literal = "Reviews"
}

reviews_n2 : Body {
    form = Repeat
    repeat = reviews_n2_repeat
}

reviews_n2_repeat : Repeat {
    collection = reviews_n2_of
    item = "g"
    key = reviews_n3_key
    body = reviews_n3
}

reviews_n2_of : Binding {
    expression = "gaps"
    resultType = "List"
    dependencies = ["gaps"]
}

reviews_n3_key : Binding {
    expression = "g.id"
    dependencies = ["g.id"]
}

reviews_n3 : Body {
    form = Call
    call = reviews_n3_call
}

reviews_n3_call : Call {
    component = ui::kit::kitStatTile
    arguments = [reviews_n3_a_id]
    slots = [reviews_n3_children]
}

reviews_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "gap"
}

reviews_n3_children : SlotFill {
    slot = "children"
    content = [reviews_n4, reviews_n5, reviews_n8]
}

reviews_n4 : Body {
    form = Call
    call = reviews_n4_call
}

reviews_n4_call : Call {
    component = ui::kit::kitLabel
    arguments = [reviews_n4_a_id]
    slots = [reviews_n4_children]
}

reviews_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

reviews_n4_children : SlotFill {
    slot = "children"
    content = [reviews_n4_text]
}

reviews_n4_text : Body {
    form = TextRuns
    runs = reviews_n4_runs
}

reviews_n4_runs : TextRuns {
    runs = [reviews_n4_r0]
}

reviews_n4_r0 : Run {
    form = Binding
    binding = reviews_n4_r0_v
}

reviews_n4_r0_v : Binding {
    expression = "g.title"
    dependencies = ["g.title"]
}

reviews_n5 : Body {
    form = Choose
    choose = reviews_n5_choose
}

reviews_n5_choose : Choose {
    predicate = reviews_n5_test
    thenBody = reviews_n6
    elseBody = reviews_n7
}

reviews_n5_test : Binding {
    expression = "present(g.reviewer)"
    resultType = "Bool"
    dependencies = ["g.reviewer"]
}

reviews_n6 : Body {
    form = Call
    call = reviews_n6_call
}

reviews_n6_call : Call {
    component = ui::kit::kitParagraph
    arguments = [reviews_n6_a_id]
    slots = [reviews_n6_children]
}

reviews_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "reviewer"
}

reviews_n6_children : SlotFill {
    slot = "children"
    content = [reviews_n6_text]
}

reviews_n6_text : Body {
    form = TextRuns
    runs = reviews_n6_runs
}

reviews_n6_runs : TextRuns {
    runs = [reviews_n6_r0, reviews_n6_r1]
}

reviews_n6_r0 : Run {
    form = Literal
    literal = "Reviewed by "
}

reviews_n6_r1 : Run {
    form = Binding
    binding = reviews_n6_r1_v
}

reviews_n6_r1_v : Binding {
    expression = "g.reviewer.name"
    dependencies = ["g.reviewer.name"]
}

reviews_n7 : Body {
    form = Call
    call = reviews_n7_call
}

reviews_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [reviews_n7_a_id]
    slots = [reviews_n7_children]
}

reviews_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unreviewed"
}

reviews_n7_children : SlotFill {
    slot = "children"
    content = [reviews_n7_text]
}

reviews_n7_text : Body {
    form = TextRuns
    runs = reviews_n7_runs
}

reviews_n7_runs : TextRuns {
    runs = [reviews_n7_r0]
}

reviews_n7_r0 : Run {
    form = Literal
    literal = "No reviewer"
}

reviews_n8 : Body {
    form = Choose
    choose = reviews_n8_choose
}

reviews_n8_choose : Choose {
    predicate = reviews_n8_test
    thenBody = reviews_n9
}

reviews_n8_test : Binding {
    expression = "g.note == absent"
    resultType = "Bool"
    dependencies = ["g.note"]
}

reviews_n9 : Body {
    form = Call
    call = reviews_n9_call
}

reviews_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [reviews_n9_a_id]
    slots = [reviews_n9_children]
}

reviews_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unnoted"
}

reviews_n9_children : SlotFill {
    slot = "children"
    content = [reviews_n9_text]
}

reviews_n9_text : Body {
    form = TextRuns
    runs = reviews_n9_runs
}

reviews_n9_runs : TextRuns {
    runs = [reviews_n9_r0]
}

reviews_n9_r0 : Run {
    form = Literal
    literal = "No note"
}
