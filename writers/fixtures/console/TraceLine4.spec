spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The answer to the last submission of an operation's form on spec-service/4, a trace line of spec-model/2 with its refusal by name and the invariants it leaves unknown or open, or the failure, with a run error by name.
traceLine4 : Component {
    symbol = "TraceLine4"
    parameters = [traceLine4_p_form]
    body = traceLine4_n0
}

traceLine4_p_form : Parameter {
    name = "form"
    valueType = "ui::FormScope<ui::TraceLine4>"
}

traceLine4_n0 : Body {
    form = Call
    call = traceLine4_n0_call
}

traceLine4_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [traceLine4_n0_a_id]
    slots = [traceLine4_n0_children]
}

traceLine4_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "answer"
}

traceLine4_n0_children : SlotFill {
    slot = "children"
    content = [traceLine4_n1, traceLine4_n3, traceLine4_n9]
}

traceLine4_n1 : Body {
    form = Choose
    choose = traceLine4_n1_choose
}

traceLine4_n1_choose : Choose {
    predicate = traceLine4_n1_test
    thenBody = traceLine4_n2
}

traceLine4_n1_test : Binding {
    expression = "form.phase == Pending"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine4_n2 : Body {
    form = Call
    call = traceLine4_n2_call
}

traceLine4_n2_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n2_a_id]
    slots = [traceLine4_n2_children]
}

traceLine4_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "pending"
}

traceLine4_n2_children : SlotFill {
    slot = "children"
    content = [traceLine4_n2_text]
}

traceLine4_n2_text : Body {
    form = TextRuns
    runs = traceLine4_n2_runs
}

traceLine4_n2_runs : TextRuns {
    runs = [traceLine4_n2_r0]
}

traceLine4_n2_r0 : Run {
    form = Literal
    literal = "Sending"
}

traceLine4_n3 : Body {
    form = Choose
    choose = traceLine4_n3_choose
}

traceLine4_n3_choose : Choose {
    predicate = traceLine4_n3_test
    thenBody = traceLine4_n4
}

traceLine4_n3_test : Binding {
    expression = "form.phase == Failed"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine4_n4 : Body {
    form = Choose
    choose = traceLine4_n4_choose
}

traceLine4_n4_choose : Choose {
    predicate = traceLine4_n4_test
    thenBody = traceLine4_n5
    elseBody = traceLine4_n6
}

traceLine4_n4_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

traceLine4_n5 : Body {
    form = Call
    call = traceLine4_n5_call
}

traceLine4_n5_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n5_a_id]
    slots = [traceLine4_n5_children]
}

traceLine4_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

traceLine4_n5_children : SlotFill {
    slot = "children"
    content = [traceLine4_n5_text]
}

traceLine4_n5_text : Body {
    form = TextRuns
    runs = traceLine4_n5_runs
}

traceLine4_n5_runs : TextRuns {
    runs = [traceLine4_n5_r0, traceLine4_n5_r1, traceLine4_n5_r2, traceLine4_n5_r3]
}

traceLine4_n5_r0 : Run {
    form = Binding
    binding = traceLine4_n5_r0_v
}

traceLine4_n5_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

traceLine4_n5_r1 : Run {
    form = Literal
    literal = " ("
}

traceLine4_n5_r2 : Run {
    form = Binding
    binding = traceLine4_n5_r2_v
}

traceLine4_n5_r2_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine4_n5_r3 : Run {
    form = Literal
    literal = ")"
}

traceLine4_n6 : Body {
    form = Choose
    choose = traceLine4_n6_choose
}

traceLine4_n6_choose : Choose {
    predicate = traceLine4_n6_test
    thenBody = traceLine4_n7
    elseBody = traceLine4_n8
}

traceLine4_n6_test : Binding {
    expression = "form.runError != \"\""
    resultType = "Bool"
    dependencies = ["form.runError"]
}

traceLine4_n7 : Body {
    form = Call
    call = traceLine4_n7_call
}

traceLine4_n7_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n7_a_id]
    slots = [traceLine4_n7_children]
}

traceLine4_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
}

traceLine4_n7_children : SlotFill {
    slot = "children"
    content = [traceLine4_n7_text]
}

traceLine4_n7_text : Body {
    form = TextRuns
    runs = traceLine4_n7_runs
}

traceLine4_n7_runs : TextRuns {
    runs = [traceLine4_n7_r0, traceLine4_n7_r1, traceLine4_n7_r2, traceLine4_n7_r3]
}

traceLine4_n7_r0 : Run {
    form = Literal
    literal = "Run error "
}

traceLine4_n7_r1 : Run {
    form = Binding
    binding = traceLine4_n7_r1_v
}

traceLine4_n7_r1_v : Binding {
    expression = "form.runError"
    dependencies = ["form.runError"]
}

traceLine4_n7_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine4_n7_r3 : Run {
    form = Binding
    binding = traceLine4_n7_r3_v
}

traceLine4_n7_r3_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine4_n8 : Body {
    form = Call
    call = traceLine4_n8_call
}

traceLine4_n8_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n8_a_id]
    slots = [traceLine4_n8_children]
}

traceLine4_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "failed"
}

traceLine4_n8_children : SlotFill {
    slot = "children"
    content = [traceLine4_n8_text]
}

traceLine4_n8_text : Body {
    form = TextRuns
    runs = traceLine4_n8_runs
}

traceLine4_n8_runs : TextRuns {
    runs = [traceLine4_n8_r0, traceLine4_n8_r1]
}

traceLine4_n8_r0 : Run {
    form = Literal
    literal = "Request failed: "
}

traceLine4_n8_r1 : Run {
    form = Binding
    binding = traceLine4_n8_r1_v
}

traceLine4_n8_r1_v : Binding {
    expression = "form.error"
    dependencies = ["form.error"]
}

traceLine4_n9 : Body {
    form = Choose
    choose = traceLine4_n9_choose
}

traceLine4_n9_choose : Choose {
    predicate = traceLine4_n9_test
    thenBody = traceLine4_n10
}

traceLine4_n9_test : Binding {
    expression = "form.phase == Answered"
    resultType = "Bool"
    dependencies = ["form.phase"]
}

traceLine4_n10 : Body {
    form = Call
    call = traceLine4_n10_call
}

traceLine4_n10_call : Call {
    component = ui::kit::kitStack
    arguments = [traceLine4_n10_a_id]
    slots = [traceLine4_n10_children]
}

traceLine4_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

traceLine4_n10_children : SlotFill {
    slot = "children"
    content = [traceLine4_n11, traceLine4_n13, traceLine4_n18, traceLine4_n20, traceLine4_n22]
}

traceLine4_n11 : Body {
    form = Choose
    choose = traceLine4_n11_choose
}

traceLine4_n11_choose : Choose {
    predicate = traceLine4_n11_test
    thenBody = traceLine4_n12
}

traceLine4_n11_test : Binding {
    expression = "form.note != \"\""
    resultType = "Bool"
    dependencies = ["form.note"]
}

traceLine4_n12 : Body {
    form = Call
    call = traceLine4_n12_call
}

traceLine4_n12_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n12_a_id]
    slots = [traceLine4_n12_children]
}

traceLine4_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "repeated"
}

traceLine4_n12_children : SlotFill {
    slot = "children"
    content = [traceLine4_n12_text]
}

traceLine4_n12_text : Body {
    form = TextRuns
    runs = traceLine4_n12_runs
}

traceLine4_n12_runs : TextRuns {
    runs = [traceLine4_n12_r0]
}

traceLine4_n12_r0 : Run {
    form = Binding
    binding = traceLine4_n12_r0_v
}

traceLine4_n12_r0_v : Binding {
    expression = "form.note"
    dependencies = ["form.note"]
}

traceLine4_n13 : Body {
    form = Choose
    choose = traceLine4_n13_choose
}

traceLine4_n13_choose : Choose {
    predicate = traceLine4_n13_test
    thenBody = traceLine4_n14
    elseBody = traceLine4_n15
}

traceLine4_n13_test : Binding {
    expression = "form.answer.outcome == Refused"
    resultType = "Bool"
    dependencies = ["form.answer.outcome"]
}

traceLine4_n14 : Body {
    form = Call
    call = traceLine4_n14_call
}

traceLine4_n14_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n14_a_id]
    slots = [traceLine4_n14_children]
}

traceLine4_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

traceLine4_n14_children : SlotFill {
    slot = "children"
    content = [traceLine4_n14_text]
}

traceLine4_n14_text : Body {
    form = TextRuns
    runs = traceLine4_n14_runs
}

traceLine4_n14_runs : TextRuns {
    runs = [traceLine4_n14_r0, traceLine4_n14_r1, traceLine4_n14_r2, traceLine4_n14_r3]
}

traceLine4_n14_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine4_n14_r1 : Run {
    form = Binding
    binding = traceLine4_n14_r1_v
}

traceLine4_n14_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine4_n14_r2 : Run {
    form = Literal
    literal = ": refusal "
}

traceLine4_n14_r3 : Run {
    form = Binding
    binding = traceLine4_n14_r3_v
}

traceLine4_n14_r3_v : Binding {
    expression = "form.answer.refusal"
    dependencies = ["form.answer.refusal"]
}

traceLine4_n15 : Body {
    form = Choose
    choose = traceLine4_n15_choose
}

traceLine4_n15_choose : Choose {
    predicate = traceLine4_n15_test
    thenBody = traceLine4_n16
    elseBody = traceLine4_n17
}

traceLine4_n15_test : Binding {
    expression = "form.answer.outcome == Moved"
    resultType = "Bool"
    dependencies = ["form.answer.outcome"]
}

traceLine4_n16 : Body {
    form = Call
    call = traceLine4_n16_call
}

traceLine4_n16_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n16_a_id]
    slots = [traceLine4_n16_children]
}

traceLine4_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "moved"
}

traceLine4_n16_children : SlotFill {
    slot = "children"
    content = [traceLine4_n16_text]
}

traceLine4_n16_text : Body {
    form = TextRuns
    runs = traceLine4_n16_runs
}

traceLine4_n16_runs : TextRuns {
    runs = [traceLine4_n16_r0, traceLine4_n16_r1, traceLine4_n16_r2, traceLine4_n16_r3, traceLine4_n16_r4, traceLine4_n16_r5]
}

traceLine4_n16_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine4_n16_r1 : Run {
    form = Binding
    binding = traceLine4_n16_r1_v
}

traceLine4_n16_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine4_n16_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine4_n16_r3 : Run {
    form = Binding
    binding = traceLine4_n16_r3_v
}

traceLine4_n16_r3_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine4_n16_r4 : Run {
    form = Literal
    literal = " to "
}

traceLine4_n16_r5 : Run {
    form = Binding
    binding = traceLine4_n16_r5_v
}

traceLine4_n16_r5_v : Binding {
    expression = "form.answer.to"
    dependencies = ["form.answer.to"]
}

traceLine4_n17 : Body {
    form = Call
    call = traceLine4_n17_call
}

traceLine4_n17_call : Call {
    component = ui::kit::kitAccessNotice
    arguments = [traceLine4_n17_a_id]
    slots = [traceLine4_n17_children]
}

traceLine4_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "outcome"
}

traceLine4_n17_children : SlotFill {
    slot = "children"
    content = [traceLine4_n17_text]
}

traceLine4_n17_text : Body {
    form = TextRuns
    runs = traceLine4_n17_runs
}

traceLine4_n17_runs : TextRuns {
    runs = [traceLine4_n17_r0, traceLine4_n17_r1, traceLine4_n17_r2, traceLine4_n17_r3, traceLine4_n17_r4, traceLine4_n17_r5]
}

traceLine4_n17_r0 : Run {
    form = Literal
    literal = "Step "
}

traceLine4_n17_r1 : Run {
    form = Binding
    binding = traceLine4_n17_r1_v
}

traceLine4_n17_r1_v : Binding {
    expression = "form.answer.step"
    dependencies = ["form.answer.step"]
}

traceLine4_n17_r2 : Run {
    form = Literal
    literal = ": "
}

traceLine4_n17_r3 : Run {
    form = Binding
    binding = traceLine4_n17_r3_v
}

traceLine4_n17_r3_v : Binding {
    expression = "form.answer.outcome"
    dependencies = ["form.answer.outcome"]
}

traceLine4_n17_r4 : Run {
    form = Literal
    literal = " in state "
}

traceLine4_n17_r5 : Run {
    form = Binding
    binding = traceLine4_n17_r5_v
}

traceLine4_n17_r5_v : Binding {
    expression = "form.answer.from"
    dependencies = ["form.answer.from"]
}

traceLine4_n18 : Body {
    form = Repeat
    repeat = traceLine4_n18_repeat
}

traceLine4_n18_repeat : Repeat {
    collection = traceLine4_n18_of
    item = "violation"
    key = traceLine_four_key_t
    body = traceLine4_n19
}

traceLine4_n18_of : Binding {
    expression = "form.answer.violations"
    resultType = "List"
    dependencies = ["form.answer.violations"]
}

traceLine_four_key_t : Binding {
    expression = "violation"
    dependencies = ["violation"]
}

traceLine4_n19 : Body {
    form = Call
    call = traceLine4_n19_call
}

traceLine4_n19_call : Call {
    component = ui::kit::kitParagraph
    arguments = [traceLine4_n19_a_id]
    slots = [traceLine4_n19_children]
}

traceLine4_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "violation"
}

traceLine4_n19_children : SlotFill {
    slot = "children"
    content = [traceLine4_n19_text]
}

traceLine4_n19_text : Body {
    form = TextRuns
    runs = traceLine4_n19_runs
}

traceLine4_n19_runs : TextRuns {
    runs = [traceLine4_n19_r0, traceLine4_n19_r1]
}

traceLine4_n19_r0 : Run {
    form = Literal
    literal = "Violates "
}

traceLine4_n19_r1 : Run {
    form = Binding
    binding = traceLine4_n19_r1_v
}

traceLine4_n19_r1_v : Binding {
    expression = "violation"
    dependencies = ["violation"]
}

traceLine4_n20 : Body {
    form = Repeat
    repeat = traceLine4_n20_repeat
}

traceLine4_n20_repeat : Repeat {
    collection = traceLine4_n20_of
    item = "unknownInvariant"
    key = traceLine_four_key_v
    body = traceLine4_n21
}

traceLine4_n20_of : Binding {
    expression = "form.answer.unknown"
    resultType = "List"
    dependencies = ["form.answer.unknown"]
}

traceLine_four_key_v : Binding {
    expression = "unknownInvariant"
    dependencies = ["unknownInvariant"]
}

traceLine4_n21 : Body {
    form = Call
    call = traceLine4_n21_call
}

traceLine4_n21_call : Call {
    component = ui::kit::kitParagraph
    arguments = [traceLine4_n21_a_id]
    slots = [traceLine4_n21_children]
}

traceLine4_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "unknown"
}

traceLine4_n21_children : SlotFill {
    slot = "children"
    content = [traceLine4_n21_text]
}

traceLine4_n21_text : Body {
    form = TextRuns
    runs = traceLine4_n21_runs
}

traceLine4_n21_runs : TextRuns {
    runs = [traceLine4_n21_r0, traceLine4_n21_r1]
}

traceLine4_n21_r0 : Run {
    form = Literal
    literal = "Leaves unknown "
}

traceLine4_n21_r1 : Run {
    form = Binding
    binding = traceLine4_n21_r1_v
}

traceLine4_n21_r1_v : Binding {
    expression = "unknownInvariant"
    dependencies = ["unknownInvariant"]
}

traceLine4_n22 : Body {
    form = Repeat
    repeat = traceLine4_n22_repeat
}

traceLine4_n22_repeat : Repeat {
    collection = traceLine4_n22_of
    item = "openInvariant"
    key = traceLine_four_key_x
    body = traceLine4_n23
}

traceLine4_n22_of : Binding {
    expression = "form.answer.open"
    resultType = "List"
    dependencies = ["form.answer.open"]
}

traceLine_four_key_x : Binding {
    expression = "openInvariant"
    dependencies = ["openInvariant"]
}

traceLine4_n23 : Body {
    form = Call
    call = traceLine4_n23_call
}

traceLine4_n23_call : Call {
    component = ui::kit::kitParagraph
    arguments = [traceLine4_n23_a_id]
    slots = [traceLine4_n23_children]
}

traceLine4_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "open"
}

traceLine4_n23_children : SlotFill {
    slot = "children"
    content = [traceLine4_n23_text]
}

traceLine4_n23_text : Body {
    form = TextRuns
    runs = traceLine4_n23_runs
}

traceLine4_n23_runs : TextRuns {
    runs = [traceLine4_n23_r0, traceLine4_n23_r1]
}

traceLine4_n23_r0 : Run {
    form = Literal
    literal = "Leaves open "
}

traceLine4_n23_r1 : Run {
    form = Binding
    binding = traceLine4_n23_r1_v
}

traceLine4_n23_r1_v : Binding {
    expression = "openInvariant"
    dependencies = ["openInvariant"]
}
