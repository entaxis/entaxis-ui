spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# The declaration of a service type, read from the model at build time.
typeView : Component {
    symbol = "TypeView"
    parameters = [typeView_p_type]
    body = typeView_n0
}

typeView_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

typeView_n0 : Body {
    form = Call
    call = typeView_n0_call
}

typeView_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [typeView_n0_a_id]
    slots = [typeView_n0_children]
}

typeView_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "declaration"
}

typeView_n0_children : SlotFill {
    slot = "children"
    content = [typeView_n1, typeView_n9, typeView_n12]
}

typeView_n1 : Body {
    form = Call
    call = typeView_n1_call
}

typeView_n1_call : Call {
    component = ui::kit::kitCollection
    arguments = [typeView_n1_a_id, typeView_n1_a_label]
    slots = [typeView_n1_children]
}

typeView_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields"
}

typeView_n1_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Fields"
}

typeView_n1_children : SlotFill {
    slot = "children"
    content = [typeView_n2]
}

typeView_n2 : Body {
    form = Repeat
    repeat = typeView_n2_repeat
}

typeView_n2_repeat : Repeat {
    collection = typeView_n2_of
    item = "field"
    key = typeView_n3_key
    body = typeView_n3
}

typeView_n2_of : Binding {
    expression = "type.fields"
    resultType = "List"
    dependencies = ["type.fields"]
}

typeView_n3_key : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n3 : Body {
    form = Call
    call = typeView_n3_call
}

typeView_n3_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n3_a_id]
    slots = [typeView_n3_children]
}

typeView_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

typeView_n3_children : SlotFill {
    slot = "children"
    content = [typeView_n4, typeView_n5, typeView_n7]
}

typeView_n4 : Body {
    form = Call
    call = typeView_n4_call
}

typeView_n4_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n4_a_id]
    slots = [typeView_n4_children]
}

typeView_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field-type"
}

typeView_n4_children : SlotFill {
    slot = "children"
    content = [typeView_n4_text]
}

typeView_n4_text : Body {
    form = TextRuns
    runs = typeView_n4_runs
}

typeView_n4_runs : TextRuns {
    runs = [typeView_n4_r0, typeView_n4_r1, typeView_n4_r2]
}

typeView_n4_r0 : Run {
    form = Binding
    binding = typeView_n4_r0_v
}

typeView_n4_r0_v : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n4_r1 : Run {
    form = Literal
    literal = ": "
}

typeView_n4_r2 : Run {
    form = Binding
    binding = typeView_n4_r2_v
}

typeView_n4_r2_v : Binding {
    expression = "field.typeText"
    dependencies = ["field.typeText"]
}

typeView_n5 : Body {
    form = Choose
    choose = typeView_n5_choose
}

typeView_n5_choose : Choose {
    predicate = typeView_n5_test
    thenBody = typeView_n6
}

typeView_n5_test : Binding {
    expression = "field.scope"
    resultType = "Bool"
    dependencies = ["field.scope"]
}

typeView_n6 : Body {
    form = Call
    call = typeView_n6_call
}

typeView_n6_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n6_a_id]
    slots = [typeView_n6_children]
}

typeView_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scope"
}

typeView_n6_children : SlotFill {
    slot = "children"
    content = [typeView_n6_text]
}

typeView_n6_text : Body {
    form = TextRuns
    runs = typeView_n6_runs
}

typeView_n6_runs : TextRuns {
    runs = [typeView_n6_r0]
}

typeView_n6_r0 : Run {
    form = Literal
    literal = "scope"
}

typeView_n7 : Body {
    form = Choose
    choose = typeView_n7_choose
}

typeView_n7_choose : Choose {
    predicate = typeView_n7_test
    thenBody = typeView_n8
}

typeView_n7_test : Binding {
    expression = "field.derived"
    resultType = "Bool"
    dependencies = ["field.derived"]
}

typeView_n8 : Body {
    form = Call
    call = typeView_n8_call
}

typeView_n8_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n8_a_id]
    slots = [typeView_n8_children]
}

typeView_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "derived"
}

typeView_n8_children : SlotFill {
    slot = "children"
    content = [typeView_n8_text]
}

typeView_n8_text : Body {
    form = TextRuns
    runs = typeView_n8_runs
}

typeView_n8_runs : TextRuns {
    runs = [typeView_n8_r0]
}

typeView_n8_r0 : Run {
    form = Literal
    literal = "derived"
}

typeView_n9 : Body {
    form = Call
    call = typeView_n9_call
}

typeView_n9_call : Call {
    component = ui::kit::kitCollection
    arguments = [typeView_n9_a_id, typeView_n9_a_label]
    slots = [typeView_n9_children]
}

typeView_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states"
}

typeView_n9_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "States"
}

typeView_n9_children : SlotFill {
    slot = "children"
    content = [typeView_n10]
}

typeView_n10 : Body {
    form = Repeat
    repeat = typeView_n10_repeat
}

typeView_n10_repeat : Repeat {
    collection = typeView_n10_of
    item = "state"
    key = typeView_n11_key
    body = typeView_n11
}

typeView_n10_of : Binding {
    expression = "type.states"
    resultType = "List"
    dependencies = ["type.states"]
}

typeView_n11_key : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n11 : Body {
    form = Call
    call = typeView_n11_call
}

typeView_n11_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n11_a_id]
    slots = [typeView_n11_children]
}

typeView_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

typeView_n11_children : SlotFill {
    slot = "children"
    content = [typeView_n11_text]
}

typeView_n11_text : Body {
    form = TextRuns
    runs = typeView_n11_runs
}

typeView_n11_runs : TextRuns {
    runs = [typeView_n11_r0]
}

typeView_n11_r0 : Run {
    form = Binding
    binding = typeView_n11_r0_v
}

typeView_n11_r0_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n12 : Body {
    form = Call
    call = typeView_n12_call
}

typeView_n12_call : Call {
    component = ui::kit::kitCollection
    arguments = [typeView_n12_a_id, typeView_n12_a_label]
    slots = [typeView_n12_children]
}

typeView_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transitions"
}

typeView_n12_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Transitions"
}

typeView_n12_children : SlotFill {
    slot = "children"
    content = [typeView_n13]
}

typeView_n13 : Body {
    form = Repeat
    repeat = typeView_n13_repeat
}

typeView_n13_repeat : Repeat {
    collection = typeView_n13_of
    item = "move"
    key = typeView_n14_key
    body = typeView_n14
}

typeView_n13_of : Binding {
    expression = "type.transitions"
    resultType = "List"
    dependencies = ["type.transitions"]
}

typeView_n14_key : Binding {
    expression = "move.index"
    dependencies = ["move.index"]
}

typeView_n14 : Body {
    form = Call
    call = typeView_n14_call
}

typeView_n14_call : Call {
    component = ui::kit::kitStack
    arguments = [typeView_n14_a_id]
    slots = [typeView_n14_children]
}

typeView_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transition"
}

typeView_n14_children : SlotFill {
    slot = "children"
    content = [typeView_n15]
}

typeView_n15 : Body {
    form = Choose
    choose = typeView_n15_choose
}

typeView_n15_choose : Choose {
    predicate = typeView_n15_test
    thenBody = typeView_n16
    elseBody = typeView_n17
}

typeView_n15_test : Binding {
    expression = "move.refusal != \"\""
    resultType = "Bool"
    dependencies = ["move.refusal"]
}

typeView_n16 : Body {
    form = Call
    call = typeView_n16_call
}

typeView_n16_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n16_a_id]
    slots = [typeView_n16_children]
}

typeView_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refused"
}

typeView_n16_children : SlotFill {
    slot = "children"
    content = [typeView_n16_text]
}

typeView_n16_text : Body {
    form = TextRuns
    runs = typeView_n16_runs
}

typeView_n16_runs : TextRuns {
    runs = [typeView_n16_r0, typeView_n16_r1, typeView_n16_r2, typeView_n16_r3, typeView_n16_r4, typeView_n16_r5, typeView_n16_r6]
}

typeView_n16_r0 : Run {
    form = Binding
    binding = typeView_n16_r0_v
}

typeView_n16_r0_v : Binding {
    expression = "move.from"
    dependencies = ["move.from"]
}

typeView_n16_r1 : Run {
    form = Literal
    literal = " to "
}

typeView_n16_r2 : Run {
    form = Binding
    binding = typeView_n16_r2_v
}

typeView_n16_r2_v : Binding {
    expression = "move.to"
    dependencies = ["move.to"]
}

typeView_n16_r3 : Run {
    form = Literal
    literal = " on "
}

typeView_n16_r4 : Run {
    form = Binding
    binding = typeView_n16_r4_v
}

typeView_n16_r4_v : Binding {
    expression = "move.event"
    dependencies = ["move.event"]
}

typeView_n16_r5 : Run {
    form = Literal
    literal = ", refused "
}

typeView_n16_r6 : Run {
    form = Binding
    binding = typeView_n16_r6_v
}

typeView_n16_r6_v : Binding {
    expression = "move.refusal"
    dependencies = ["move.refusal"]
}

typeView_n17 : Body {
    form = Call
    call = typeView_n17_call
}

typeView_n17_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n17_a_id]
    slots = [typeView_n17_children]
}

typeView_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "move"
}

typeView_n17_children : SlotFill {
    slot = "children"
    content = [typeView_n17_text]
}

typeView_n17_text : Body {
    form = TextRuns
    runs = typeView_n17_runs
}

typeView_n17_runs : TextRuns {
    runs = [typeView_n17_r0, typeView_n17_r1, typeView_n17_r2, typeView_n17_r3, typeView_n17_r4]
}

typeView_n17_r0 : Run {
    form = Binding
    binding = typeView_n17_r0_v
}

typeView_n17_r0_v : Binding {
    expression = "move.from"
    dependencies = ["move.from"]
}

typeView_n17_r1 : Run {
    form = Literal
    literal = " to "
}

typeView_n17_r2 : Run {
    form = Binding
    binding = typeView_n17_r2_v
}

typeView_n17_r2_v : Binding {
    expression = "move.to"
    dependencies = ["move.to"]
}

typeView_n17_r3 : Run {
    form = Literal
    literal = " on "
}

typeView_n17_r4 : Run {
    form = Binding
    binding = typeView_n17_r4_v
}

typeView_n17_r4_v : Binding {
    expression = "move.event"
    dependencies = ["move.event"]
}
