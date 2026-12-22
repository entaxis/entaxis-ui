spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The answer to the last submission of an event form, a refusal by name, or the failure, with a run error by name.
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
    component = ui::kit::kitStack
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
    content = [traceLine_n1, traceLine_n3, traceLine_n9]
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
    component = ui::kit::kitAccessNotice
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
    form = Choose
    choose = traceLine_n4_choose
}

traceLine_n4_choose : Choose {
    predicate = traceLine_n4_test
    thenBody = traceLine_n5
    elseBody = traceLine_n6
}

traceLine_n4_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

traceLine_n5 : Body {
    form = Call
    call = traceLine_n5_call
}

traceLine_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n5_a_id]
    slots = [traceLine_n5_children]
}

traceLine_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

traceLine_n5_children : SlotFill {
    slot = "children"
    content = [traceLine_n5_text]
}

traceLine_n5_text : Body {
    form = TextRuns
    runs = traceLine_n5_runs
}

traceLine_n5_runs : TextRuns {
    runs = [traceLine_n5_r0, traceLine_n5_r1, traceLine_n5_r2, traceLine_n5_r3]
}

traceLine_n5_r0 : Run {
    form = Binding
    binding = traceLine_n5_r0_v
}

traceLine_n5_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

traceLine_n5_r1 : Run {
    form = Literal
    literal = " ("
}

traceLine_n5_r2 : Run {
    form = Binding
    binding = traceLine_n5_r2_v
}

traceLine_n5_r2_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine_n5_r3 : Run {
    form = Literal
    literal = ")"
}

traceLine_n6 : Body {
    form = Choose
    choose = traceLine_n6_choose
}

traceLine_n6_choose : Choose {
    predicate = traceLine_n6_test
    thenBody = traceLine_n7
    elseBody = traceLine_n8
}

traceLine_n6_test : Binding {
    expression = "form.runError != \"\""
    resultType = "Bool"
    dependencies = ["form.runError"]
}

traceLine_n7 : Body {
    form = Call
    call = traceLine_n7_call
}

traceLine_n7_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n7_a_id]
    slots = [traceLine_n7_children]
}

traceLine_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
}

traceLine_n7_children : SlotFill {
    slot = "children"
    content = [traceLine_n7_text]
}

traceLine_n7_text : Body {
    form = TextRuns
    runs = traceLine_n7_runs
}

traceLine_n7_runs : TextRuns {
    runs = [traceLine_n7_r0, traceLine_n7_r1, traceLine_n7_r2, traceLine_n7_r3]
}

traceLine_n7_r0 : Run {
    form = Literal
    literal = "Run error "
}

traceLine_n7_r1 : Run {
    form = Binding
    binding = traceLine_n7_r1_v
}

traceLine_n7_r1_v : Binding {
    expression = "form.runError"
    dependencies = ["form.runError"]
}

traceLine_n7_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine_n7_r3 : Run {
    form = Binding
    binding = traceLine_n7_r3_v
}

traceLine_n7_r3_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine_n8 : Body {
    form = Call
    call = traceLine_n8_call
}

traceLine_n8_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n8_a_id]
    slots = [traceLine_n8_children]
}

traceLine_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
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
    runs = [traceLine_n8_r0, traceLine_n8_r1]
}

traceLine_n8_r0 : Run {
    form = Literal
    literal = "Request failed: "
}

traceLine_n8_r1 : Run {
    form = Binding
    binding = traceLine_n8_r1_v
}

traceLine_n8_r1_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine_n9 : Body {
    form = Choose
    choose = traceLine_n9_choose
}

traceLine_n9_choose : Choose {
    predicate = traceLine_n9_test
    thenBody = traceLine_n10
}

traceLine_n9_test : Binding {
    expression = "form.phase == Answered"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine_n10 : Body {
    form = Call
    call = traceLine_n10_call
}

traceLine_n10_call : Call {
    component = ui::kit::kitStack
    arguments = [traceLine_n10_a_id]
    slots = [traceLine_n10_children]
}

traceLine_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

traceLine_n10_children : SlotFill {
    slot = "children"
    content = [traceLine_n11, traceLine_n13, traceLine_n18]
}

traceLine_n11 : Body {
    form = Choose
    choose = traceLine_n11_choose
}

traceLine_n11_choose : Choose {
    predicate = traceLine_n11_test
    thenBody = traceLine_n12
}

traceLine_n11_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

traceLine_n12 : Body {
    form = Call
    call = traceLine_n12_call
}

traceLine_n12_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n12_a_id]
    slots = [traceLine_n12_children]
}

traceLine_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "repeated"
}

traceLine_n12_children : SlotFill {
    slot = "children"
    content = [traceLine_n12_text]
}

traceLine_n12_text : Body {
    form = TextRuns
    runs = traceLine_n12_runs
}

traceLine_n12_runs : TextRuns {
    runs = [traceLine_n12_r0]
}

traceLine_n12_r0 : Run {
    form = Binding
    binding = traceLine_n12_r0_v
}

traceLine_n12_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

traceLine_n13 : Body {
    form = Choose
    choose = traceLine_n13_choose
}

traceLine_n13_choose : Choose {
    predicate = traceLine_n13_test
    thenBody = traceLine_n14
    elseBody = traceLine_n15
}

traceLine_n13_test : Binding {
    expression = "form.answer.refusal != \"\""
    resultType = "Bool"
    dependencies = ["form.answer.refusal"]
}

traceLine_n14 : Body {
    form = Call
    call = traceLine_n14_call
}

traceLine_n14_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n14_a_id]
    slots = [traceLine_n14_children]
}

traceLine_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

traceLine_n14_children : SlotFill {
    slot = "children"
    content = [traceLine_n14_text]
}

traceLine_n14_text : Body {
    form = TextRuns
    runs = traceLine_n14_runs
}

traceLine_n14_runs : TextRuns {
    runs = [traceLine_n14_r0, traceLine_n14_r1, traceLine_n14_r2, traceLine_n14_r3]
}

traceLine_n14_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n14_r1 : Run {
    form = Binding
    binding = traceLine_n14_r1_v
}

traceLine_n14_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n14_r2 : Run {
    form = Literal
    literal = ": refusal "
}

traceLine_n14_r3 : Run {
    form = Binding
    binding = traceLine_n14_r3_v
}

traceLine_n14_r3_v : Binding {
    expression = "form.answer.refusal"
    dependencies = ["form.answer.refusal"]
}

traceLine_n15 : Body {
    form = Choose
    choose = traceLine_n15_choose
}

traceLine_n15_choose : Choose {
    predicate = traceLine_n15_test
    thenBody = traceLine_n16
    elseBody = traceLine_n17
}

traceLine_n15_test : Binding {
    expression = "form.answer.outcome == Moved"
    resultType = "Bool"
    dependencies = ["form.answer.outcome"]
}

traceLine_n16 : Body {
    form = Call
    call = traceLine_n16_call
}

traceLine_n16_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n16_a_id]
    slots = [traceLine_n16_children]
}

traceLine_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "moved"
}

traceLine_n16_children : SlotFill {
    slot = "children"
    content = [traceLine_n16_text]
}

traceLine_n16_text : Body {
    form = TextRuns
    runs = traceLine_n16_runs
}

traceLine_n16_runs : TextRuns {
    runs = [traceLine_n16_r0, traceLine_n16_r1, traceLine_n16_r2, traceLine_n16_r3, traceLine_n16_r4, traceLine_n16_r5]
}

traceLine_n16_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n16_r1 : Run {
    form = Binding
    binding = traceLine_n16_r1_v
}

traceLine_n16_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n16_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine_n16_r3 : Run {
    form = Binding
    binding = traceLine_n16_r3_v
}

traceLine_n16_r3_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine_n16_r4 : Run {
    form = Literal
    literal = " to "
}

traceLine_n16_r5 : Run {
    form = Binding
    binding = traceLine_n16_r5_v
}

traceLine_n16_r5_v : Binding {
    expression = "form.answer.to"
    dependencies = ["form.answer.to"]
}

traceLine_n17 : Body {
    form = Call
    call = traceLine_n17_call
}

traceLine_n17_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine_n17_a_id]
    slots = [traceLine_n17_children]
}

traceLine_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "outcome"
}

traceLine_n17_children : SlotFill {
    slot = "children"
    content = [traceLine_n17_text]
}

traceLine_n17_text : Body {
    form = TextRuns
    runs = traceLine_n17_runs
}

traceLine_n17_runs : TextRuns {
    runs = [traceLine_n17_r0, traceLine_n17_r1, traceLine_n17_r2, traceLine_n17_r3, traceLine_n17_r4, traceLine_n17_r5]
}

traceLine_n17_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine_n17_r1 : Run {
    form = Binding
    binding = traceLine_n17_r1_v
}

traceLine_n17_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine_n17_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine_n17_r3 : Run {
    form = Binding
    binding = traceLine_n17_r3_v
}

traceLine_n17_r3_v : Binding {
    expression = "form.answer.outcome"
    dependencies = ["form.answer.outcome"]
}

traceLine_n17_r4 : Run {
    form = Literal
    literal = " in state "
}

traceLine_n17_r5 : Run {
    form = Binding
    binding = traceLine_n17_r5_v
}

traceLine_n17_r5_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine_n18 : Body {
    form = Repeat
    repeat = traceLine_n18_repeat
}

traceLine_n18_repeat : Repeat {
    collection = traceLine_n18_of
    item = "violation"
    key = traceLine_key_t
    body = traceLine_n19
}

traceLine_n18_of : Binding {
    expression = "form.answer.violations"
    resultType = "List"
    dependencies = ["form.answer.violations"]
}

traceLine_key_t : Binding {
    expression = "violation"
    dependencies = ["violation"]
}

traceLine_n19 : Body {
    form = Call
    call = traceLine_n19_call
}

traceLine_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [traceLine_n19_a_id]
    slots = [traceLine_n19_children]
}

traceLine_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "violation"
}

traceLine_n19_children : SlotFill {
    slot = "children"
    content = [traceLine_n19_text]
}

traceLine_n19_text : Body {
    form = TextRuns
    runs = traceLine_n19_runs
}

traceLine_n19_runs : TextRuns {
    runs = [traceLine_n19_r0, traceLine_n19_r1]
}

traceLine_n19_r0 : Run {
    form = Literal
    literal = "Violates "
}

traceLine_n19_r1 : Run {
    form = Binding
    binding = traceLine_n19_r1_v
}

traceLine_n19_r1_v : Binding {
    expression = "violation"
    dependencies = ["violation"]
}
