spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# The declaration of a service type, read from the model at build time, its fields and states in labelled rows and its transitions in a table in a section closed at first.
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
    content = [typeView_n1, typeView_n11]
}

typeView_n1 : Body {
    form = Call
    call = typeView_n1_call
}

typeView_n1_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n1_a_id]
    slots = [typeView_n1_children]
}

typeView_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields-row"
}

typeView_n1_children : SlotFill {
    slot = "children"
    content = [typeView_n2, typeView_n3]
}

typeView_n2 : Body {
    form = Call
    call = typeView_n2_call
}

typeView_n2_call : Call {
    component = ui::kit::kitLabel
    arguments = [typeView_n2_a_id]
    slots = [typeView_n2_children]
}

typeView_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields-label"
}

typeView_n2_children : SlotFill {
    slot = "children"
    content = [typeView_n2_text]
}

typeView_n2_text : Body {
    form = TextRuns
    runs = typeView_n2_runs
}

typeView_n2_runs : TextRuns {
    runs = [typeView_n2_r0]
}

typeView_n2_r0 : Run {
    form = Literal
    literal = "Fields"
}

typeView_n3 : Body {
    form = Call
    call = typeView_n3_call
}

typeView_n3_call : Call {
    component = ui::kit::kitTagList
    arguments = [typeView_n3_a_id, typeView_n3_a_label]
    slots = [typeView_n3_children]
}

typeView_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields"
}

typeView_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Fields"
}

typeView_n3_children : SlotFill {
    slot = "children"
    content = [typeView_n4]
}

typeView_n4 : Body {
    form = Repeat
    repeat = typeView_n4_repeat
}

typeView_n4_repeat : Repeat {
    collection = typeView_n4_of
    item = "field"
    key = typeView_n5_key
    body = typeView_n5
}

typeView_n4_of : Binding {
    expression = "type.fields"
    resultType = "List"
    dependencies = ["type.fields"]
}

typeView_n5_key : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n5 : Body {
    form = Call
    call = typeView_n5_call
}

typeView_n5_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n5_a_id]
    slots = [typeView_n5_children]
}

typeView_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

typeView_n5_children : SlotFill {
    slot = "children"
    content = [typeView_n6, typeView_n7, typeView_n9]
}

typeView_n6 : Body {
    form = Call
    call = typeView_n6_call
}

typeView_n6_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n6_a_id]
    slots = [typeView_n6_children]
}

typeView_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field-type"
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
    runs = [typeView_n6_r0, typeView_n6_r1, typeView_n6_r2]
}

typeView_n6_r0 : Run {
    form = Binding
    binding = typeView_n6_r0_v
}

typeView_n6_r0_v : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n6_r1 : Run {
    form = Literal
    literal = ": "
}

typeView_n6_r2 : Run {
    form = Binding
    binding = typeView_n6_r2_v
}

typeView_n6_r2_v : Binding {
    expression = "field.typeText"
    dependencies = ["field.typeText"]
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
    expression = "field.scope"
    resultType = "Bool"
    dependencies = ["field.scope"]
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
    literal = "scope"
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
    literal = "scope"
}

typeView_n9 : Body {
    form = Choose
    choose = typeView_n9_choose
}

typeView_n9_choose : Choose {
    predicate = typeView_n9_test
    thenBody = typeView_n10
}

typeView_n9_test : Binding {
    expression = "field.derived"
    resultType = "Bool"
    dependencies = ["field.derived"]
}

typeView_n10 : Body {
    form = Call
    call = typeView_n10_call
}

typeView_n10_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n10_a_id]
    slots = [typeView_n10_children]
}

typeView_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "derived"
}

typeView_n10_children : SlotFill {
    slot = "children"
    content = [typeView_n10_text]
}

typeView_n10_text : Body {
    form = TextRuns
    runs = typeView_n10_runs
}

typeView_n10_runs : TextRuns {
    runs = [typeView_n10_r0]
}

typeView_n10_r0 : Run {
    form = Literal
    literal = "derived"
}

typeView_n11 : Body {
    form = Choose
    choose = typeView_n11_choose
}

typeView_n11_choose : Choose {
    predicate = typeView_n11_test
    thenBody = typeView_n12
}

typeView_n11_test : Binding {
    expression = "type.stateField != \"\""
    resultType = "Bool"
    dependencies = ["type.stateField"]
}

typeView_n12 : Body {
    form = Call
    call = typeView_n12_call
}

typeView_n12_call : Call {
    component = ui::kit::kitStack
    arguments = [typeView_n12_a_id]
    slots = [typeView_n12_children]
}

typeView_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "machine"
}

typeView_n12_children : SlotFill {
    slot = "children"
    content = [typeView_n13, typeView_n18]
}

typeView_n13 : Body {
    form = Call
    call = typeView_n13_call
}

typeView_n13_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n13_a_id]
    slots = [typeView_n13_children]
}

typeView_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states-row"
}

typeView_n13_children : SlotFill {
    slot = "children"
    content = [typeView_n14, typeView_n15]
}

typeView_n14 : Body {
    form = Call
    call = typeView_n14_call
}

typeView_n14_call : Call {
    component = ui::kit::kitLabel
    arguments = [typeView_n14_a_id]
    slots = [typeView_n14_children]
}

typeView_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states-label"
}

typeView_n14_children : SlotFill {
    slot = "children"
    content = [typeView_n14_text]
}

typeView_n14_text : Body {
    form = TextRuns
    runs = typeView_n14_runs
}

typeView_n14_runs : TextRuns {
    runs = [typeView_n14_r0]
}

typeView_n14_r0 : Run {
    form = Literal
    literal = "States"
}

typeView_n15 : Body {
    form = Call
    call = typeView_n15_call
}

typeView_n15_call : Call {
    component = ui::kit::kitTagList
    arguments = [typeView_n15_a_id, typeView_n15_a_label]
    slots = [typeView_n15_children]
}

typeView_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states"
}

typeView_n15_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "States"
}

typeView_n15_children : SlotFill {
    slot = "children"
    content = [typeView_n16]
}

typeView_n16 : Body {
    form = Repeat
    repeat = typeView_n16_repeat
}

typeView_n16_repeat : Repeat {
    collection = typeView_n16_of
    item = "state"
    key = typeView_n17_key
    body = typeView_n17
}

typeView_n16_of : Binding {
    expression = "type.states"
    resultType = "List"
    dependencies = ["type.states"]
}

typeView_n17_key : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n17 : Body {
    form = Call
    call = typeView_n17_call
}

typeView_n17_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n17_a_id]
    slots = [typeView_n17_children]
}

typeView_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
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
    runs = [typeView_n17_r0]
}

typeView_n17_r0 : Run {
    form = Binding
    binding = typeView_n17_r0_v
}

typeView_n17_r0_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n18 : Body {
    form = Call
    call = typeView_n18_call
}

typeView_n18_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [typeView_n18_a_id, typeView_n18_a_label]
    slots = [typeView_n18_children]
}

typeView_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transitions-section"
}

typeView_n18_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Transitions"
}

typeView_n18_children : SlotFill {
    slot = "children"
    content = [typeView_n19]
}

typeView_n19 : Body {
    form = Call
    call = typeView_n19_call
}

typeView_n19_call : Call {
    component = ui::kit::kitDataTable
    arguments = [typeView_n19_a_id]
    slots = [typeView_n19_children]
}

typeView_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transitions"
}

typeView_n19_children : SlotFill {
    slot = "children"
    content = [typeView_n20, typeView_n25]
}

typeView_n20 : Body {
    form = Element
    element = typeView_n20_el
}

typeView_n20_el : Element {
    id = "head"
    kind = TableRow
    children = [typeView_n21, typeView_n22, typeView_n23, typeView_n24]
}

typeView_n21 : Body {
    form = Call
    call = typeView_n21_call
}

typeView_n21_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n21_a_id]
    slots = [typeView_n21_children]
}

typeView_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "from"
}

typeView_n21_children : SlotFill {
    slot = "children"
    content = [typeView_n21_text]
}

typeView_n21_text : Body {
    form = TextRuns
    runs = typeView_n21_runs
}

typeView_n21_runs : TextRuns {
    runs = [typeView_n21_r0]
}

typeView_n21_r0 : Run {
    form = Literal
    literal = "From"
}

typeView_n22 : Body {
    form = Call
    call = typeView_n22_call
}

typeView_n22_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n22_a_id]
    slots = [typeView_n22_children]
}

typeView_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "to"
}

typeView_n22_children : SlotFill {
    slot = "children"
    content = [typeView_n22_text]
}

typeView_n22_text : Body {
    form = TextRuns
    runs = typeView_n22_runs
}

typeView_n22_runs : TextRuns {
    runs = [typeView_n22_r0]
}

typeView_n22_r0 : Run {
    form = Literal
    literal = "To"
}

typeView_n23 : Body {
    form = Call
    call = typeView_n23_call
}

typeView_n23_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n23_a_id]
    slots = [typeView_n23_children]
}

typeView_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

typeView_n23_children : SlotFill {
    slot = "children"
    content = [typeView_n23_text]
}

typeView_n23_text : Body {
    form = TextRuns
    runs = typeView_n23_runs
}

typeView_n23_runs : TextRuns {
    runs = [typeView_n23_r0]
}

typeView_n23_r0 : Run {
    form = Literal
    literal = "Event"
}

typeView_n24 : Body {
    form = Call
    call = typeView_n24_call
}

typeView_n24_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n24_a_id]
    slots = [typeView_n24_children]
}

typeView_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

typeView_n24_children : SlotFill {
    slot = "children"
    content = [typeView_n24_text]
}

typeView_n24_text : Body {
    form = TextRuns
    runs = typeView_n24_runs
}

typeView_n24_runs : TextRuns {
    runs = [typeView_n24_r0]
}

typeView_n24_r0 : Run {
    form = Literal
    literal = "Refused"
}

typeView_n25 : Body {
    form = Repeat
    repeat = typeView_n25_repeat
}

typeView_n25_repeat : Repeat {
    collection = typeView_n25_of
    item = "move"
    key = typeView_n26_key
    body = typeView_n26
}

typeView_n25_of : Binding {
    expression = "type.transitions"
    resultType = "List"
    dependencies = ["type.transitions"]
}

typeView_n26_key : Binding {
    expression = "move.index"
    dependencies = ["move.index"]
}

typeView_n26 : Body {
    form = Element
    element = typeView_n26_el
}

typeView_n26_el : Element {
    id = "transition"
    kind = TableRow
    children = [typeView_n27, typeView_n28, typeView_n29, typeView_n30]
}

typeView_n27 : Body {
    form = Call
    call = typeView_n27_call
}

typeView_n27_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n27_a_id]
    slots = [typeView_n27_children]
}

typeView_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "from"
}

typeView_n27_children : SlotFill {
    slot = "children"
    content = [typeView_n27_text]
}

typeView_n27_text : Body {
    form = TextRuns
    runs = typeView_n27_runs
}

typeView_n27_runs : TextRuns {
    runs = [typeView_n27_r0]
}

typeView_n27_r0 : Run {
    form = Binding
    binding = typeView_n27_r0_v
}

typeView_n27_r0_v : Binding {
    expression = "move.from"
    dependencies = ["move.from"]
}

typeView_n28 : Body {
    form = Call
    call = typeView_n28_call
}

typeView_n28_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n28_a_id]
    slots = [typeView_n28_children]
}

typeView_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "to"
}

typeView_n28_children : SlotFill {
    slot = "children"
    content = [typeView_n28_text]
}

typeView_n28_text : Body {
    form = TextRuns
    runs = typeView_n28_runs
}

typeView_n28_runs : TextRuns {
    runs = [typeView_n28_r0]
}

typeView_n28_r0 : Run {
    form = Binding
    binding = typeView_n28_r0_v
}

typeView_n28_r0_v : Binding {
    expression = "move.to"
    dependencies = ["move.to"]
}

typeView_n29 : Body {
    form = Call
    call = typeView_n29_call
}

typeView_n29_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n29_a_id]
    slots = [typeView_n29_children]
}

typeView_n29_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

typeView_n29_children : SlotFill {
    slot = "children"
    content = [typeView_n29_text]
}

typeView_n29_text : Body {
    form = TextRuns
    runs = typeView_n29_runs
}

typeView_n29_runs : TextRuns {
    runs = [typeView_n29_r0]
}

typeView_n29_r0 : Run {
    form = Binding
    binding = typeView_n29_r0_v
}

typeView_n29_r0_v : Binding {
    expression = "move.event"
    dependencies = ["move.event"]
}

typeView_n30 : Body {
    form = Call
    call = typeView_n30_call
}

typeView_n30_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n30_a_id]
    slots = [typeView_n30_children]
}

typeView_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

typeView_n30_children : SlotFill {
    slot = "children"
    content = [typeView_n30_text]
}

typeView_n30_text : Body {
    form = TextRuns
    runs = typeView_n30_runs
}

typeView_n30_runs : TextRuns {
    runs = [typeView_n30_r0]
}

typeView_n30_r0 : Run {
    form = Binding
    binding = typeView_n30_r0_v
}

typeView_n30_r0_v : Binding {
    expression = "move.refusal"
    dependencies = ["move.refusal"]
}
