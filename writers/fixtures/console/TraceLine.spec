spec 0.1

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The answer to the last submission of an event form, a refusal by name, or the failure.
traceLine : Component {
    symbol = "TraceLine"
    parameters = [traceLine_p_form]
    body = traceLine_n0
}

traceLine_p_form : Parameter {
    name = "form"
    valueType = "ui::FormScope<ui::TraceLine>"
}

traceLine_n0 : Body {
    form = Call
    call = traceLine_n0_call
}

traceLine_n0_call : Call {
    component = kitStack
    arguments = [traceLine_n0_a_id]
    slots = [traceLine_n0_children]
}

traceLine_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

traceLine_n0_children : SlotFill {
    slot = "children"
    content = [traceLine_n1, traceLine_n3, traceLine_n5]
}

traceLine_n1 : Body {
    form = Choose
    choose = traceLine_n1_choose
}

traceLine_n1_choose : Choose {
    predicate = traceLine_n1_test
    thenBody = traceLine_n2
}

traceLine_n1_test : Binding {
    expression = "form.phase == Pending"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine_n2 : Body {
    form = Call
    call = traceLine_n2_call
}

traceLine_n2_call : Call {
    component = kitAccessNotice
    arguments = [traceLine_n2_a_id]
    slots = [traceLine_n2_children]
}

traceLine_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "pending"
}

traceLine_n2_children : SlotFill {
    slot = "children"
    content = [traceLine_n2_text]
}

traceLine_n2_text : Body {
    form = TextRuns
    runs = traceLine_n2_runs
}

traceLine_n2_runs : TextRuns {
    runs = [traceLine_n2_r0]
}

traceLine_n2_r0 : Run {
    form = Literal
    literal = "Sending"
}

traceLine_n3 : Body {
    form = Choose
    choose = traceLine_n3_choose
}

traceLine_n3_choose : Choose {
    predicate = traceLine_n3_test
    thenBody = traceLine_n4
}

traceLine_n3_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine_n4 : Body {
    form = Call
    call = traceLine_n4_call
}

traceLine_n4_call : Call {
    component = kitAccessNotice
    arguments = [traceLine_n4_a_id]
    slots = [traceLine_n4_children]
}

traceLine_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

traceLine_n4_children : SlotFill {
    slot = "children"
    content = [traceLine_n4_text]
}

traceLine_n4_text : Body {
    form = TextRuns
    runs = traceLine_n4_runs
}

traceLine_n4_runs : TextRuns {
    runs = [traceLine_n4_r0, traceLine_n4_r1]
}

traceLine_n4_r0 : Run {
    form = Literal
    literal = "Request failed: "
}

traceLine_n4_r1 : Run {
    form = Binding
    binding = traceLine_n4_r1_v
}

traceLine_n4_r1_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine_n5 : Body {
    form = Choose
    choose = traceLine_n5_choose
}

traceLine_n5_choose : Choose {
    predicate = traceLine_n5_test
    thenBody = traceLine_n6
}

traceLine_n5_test : Binding {
    expression = "form.phase == Answered"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine_n6 : Body {
    form = Call
    call = traceLine_n6_call
}

traceLine_n6_call : Call {
    component = kitStack
    arguments = [traceLine_n6_a_id]
    slots = [traceLine_n6_children]
}

traceLine_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

traceLine_n6_children : SlotFill {
    slot = "children"
    content = [traceLine_n7, traceLine_n12]
}

traceLine_n7 : Body {
    form = Choose
    choose = traceLine_n7_choose
}

traceLine_n7_choose : Choose {
    predicate = traceLine_n7_test
    thenBody = traceLine_n8
    elseBody = traceLine_n9
}

traceLine_n7_test : Binding {
    expression = "form.answer.refusal != \"\""
    resultType = "Bool"
    dependencies = ["form.answer.refusal"]
}

traceLine_n8 : Body {
    form = Call
    call = traceLine_n8_call
}

traceLine_n8_call : Call {
    component = kitAccessNotice
    arguments = [traceLine_n8_a_id]
    slots = [traceLine_n8_children]
}

traceLine_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

traceLine_n8_children : SlotFill {
    slot = "children"
    content = [traceLine_n8_text]
}

traceLine_n8_text : Body {
    form = TextRuns
    runs = traceLine_n8_runs
}

traceLine_n8_runs : TextRuns {
    runs = [traceLine_n8_r0, traceLine_n8_r1, traceLine_n8_r2, traceLine_n8_r3]
}

traceLine_n8_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n8_r1 : Run {
    form = Binding
    binding = traceLine_n8_r1_v
}

traceLine_n8_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n8_r2 : Run {
    form = Literal
    literal = ": refusal "
}

traceLine_n8_r3 : Run {
    form = Binding
    binding = traceLine_n8_r3_v
}

traceLine_n8_r3_v : Binding {
    expression = "form.answer.refusal"
    dependencies = ["form.answer.refusal"]
}

traceLine_n9 : Body {
    form = Choose
    choose = traceLine_n9_choose
}

traceLine_n9_choose : Choose {
    predicate = traceLine_n9_test
    thenBody = traceLine_n10
    elseBody = traceLine_n11
}

traceLine_n9_test : Binding {
    expression = "form.answer.outcome == Moved"
    resultType = "Bool"
    dependencies = ["form.answer.outcome"]
}

traceLine_n10 : Body {
    form = Call
    call = traceLine_n10_call
}

traceLine_n10_call : Call {
    component = kitAccessNotice
    arguments = [traceLine_n10_a_id]
    slots = [traceLine_n10_children]
}

traceLine_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "moved"
}

traceLine_n10_children : SlotFill {
    slot = "children"
    content = [traceLine_n10_text]
}

traceLine_n10_text : Body {
    form = TextRuns
    runs = traceLine_n10_runs
}

traceLine_n10_runs : TextRuns {
    runs = [traceLine_n10_r0, traceLine_n10_r1, traceLine_n10_r2, traceLine_n10_r3, traceLine_n10_r4, traceLine_n10_r5]
}

traceLine_n10_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n10_r1 : Run {
    form = Binding
    binding = traceLine_n10_r1_v
}

traceLine_n10_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n10_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine_n10_r3 : Run {
    form = Binding
    binding = traceLine_n10_r3_v
}

traceLine_n10_r3_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine_n10_r4 : Run {
    form = Literal
    literal = " to "
}

traceLine_n10_r5 : Run {
    form = Binding
    binding = traceLine_n10_r5_v
}

traceLine_n10_r5_v : Binding {
    expression = "form.answer.to"
    dependencies = ["form.answer.to"]
}

traceLine_n11 : Body {
    form = Call
    call = traceLine_n11_call
}

traceLine_n11_call : Call {
    component = kitAccessNotice
    arguments = [traceLine_n11_a_id]
    slots = [traceLine_n11_children]
}

traceLine_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "outcome"
}

traceLine_n11_children : SlotFill {
    slot = "children"
    content = [traceLine_n11_text]
}

traceLine_n11_text : Body {
    form = TextRuns
    runs = traceLine_n11_runs
}

traceLine_n11_runs : TextRuns {
    runs = [traceLine_n11_r0, traceLine_n11_r1, traceLine_n11_r2, traceLine_n11_r3, traceLine_n11_r4, traceLine_n11_r5]
}

traceLine_n11_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n11_r1 : Run {
    form = Binding
    binding = traceLine_n11_r1_v
}

traceLine_n11_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n11_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine_n11_r3 : Run {
    form = Binding
    binding = traceLine_n11_r3_v
}

traceLine_n11_r3_v : Binding {
    expression = "form.answer.outcome"
    dependencies = ["form.answer.outcome"]
}

traceLine_n11_r4 : Run {
    form = Literal
    literal = " in state "
}

traceLine_n11_r5 : Run {
    form = Binding
    binding = traceLine_n11_r5_v
}

traceLine_n11_r5_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine_n12 : Body {
    form = Repeat
    repeat = traceLine_n12_repeat
}

traceLine_n12_repeat : Repeat {
    collection = traceLine_n12_of
    item = "violation"
    key = traceLine_n13_key
    body = traceLine_n13
}

traceLine_n12_of : Binding {
    expression = "form.answer.violations"
    resultType = "List"
    dependencies = ["form.answer.violations"]
}

traceLine_n13_key : Binding {
    expression = "violation"
    dependencies = ["violation"]
}

traceLine_n13 : Body {
    form = Call
    call = traceLine_n13_call
}

traceLine_n13_call : Call {
    component = kitParagraph
    arguments = [traceLine_n13_a_id]
    slots = [traceLine_n13_children]
}

traceLine_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "violation"
}

traceLine_n13_children : SlotFill {
    slot = "children"
    content = [traceLine_n13_text]
}

traceLine_n13_text : Body {
    form = TextRuns
    runs = traceLine_n13_runs
}

traceLine_n13_runs : TextRuns {
    runs = [traceLine_n13_r0, traceLine_n13_r1]
}

traceLine_n13_r0 : Run {
    form = Literal
    literal = "Violates "
}

traceLine_n13_r1 : Run {
    form = Binding
    binding = traceLine_n13_r1_v
}

traceLine_n13_r1_v : Binding {
    expression = "violation"
    dependencies = ["violation"]
}
