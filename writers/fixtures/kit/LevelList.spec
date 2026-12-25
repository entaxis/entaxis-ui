spec 0.1

package ui::kit

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# The levels of a model as a numbered list, one entry for each in the order the page names them - the level it gives itself, the name of its system, the system it refines and the part of it, and how much it holds, with what it adds to the level above.
kitLevelList : Component {
    symbol = "LevelList"
    parameters = [kitLevelList_p_id, kitLevelList_p_levels, kitLevelList_p_levelLabel, kitLevelList_p_refinesLabel, kitLevelList_p_partLabel, kitLevelList_p_detailLabel, kitLevelList_p_addedLabel]
    body = kitLevelList_n0
}

kitLevelList_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitLevelList_p_levels : Parameter {
    name = "levels"
    valueType = "List<ui::Level>"
}

kitLevelList_p_levelLabel : Parameter {
    name = "levelLabel"
    valueType = "Text"
    default = "Level"
}

kitLevelList_p_refinesLabel : Parameter {
    name = "refinesLabel"
    valueType = "Text"
    default = "refines"
}

kitLevelList_p_partLabel : Parameter {
    name = "partLabel"
    valueType = "Text"
    default = "part"
}

kitLevelList_p_detailLabel : Parameter {
    name = "detailLabel"
    valueType = "Text"
    default = "Detail:"
}

kitLevelList_p_addedLabel : Parameter {
    name = "addedLabel"
    valueType = "Text"
    default = "over the level above:"
}

kitLevelList_n0 : Body {
    form = Element
    element = kitLevelList_n0_el
}

kitLevelList_n0_el : Element {
    id = "n0"
    kind = OrderedList
    anchor = kitLevelList_n0_id
    children = [kitLevelList_n1]
}

kitLevelList_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitLevelList_n1 : Body {
    form = Repeat
    repeat = kitLevelList_n1_repeat
}

kitLevelList_n1_repeat : Repeat {
    collection = kitLevelList_n1_of
    item = "l"
    key = kitLevelList_key_c
    body = kitLevelList_n2
}

kitLevelList_n1_of : Binding {
    expression = "levels"
    resultType = "List"
    dependencies = ["levels"]
}

kitLevelList_key_c : Binding {
    expression = "l.key"
    dependencies = ["l.key"]
}

kitLevelList_n2 : Body {
    form = Call
    call = kitLevelList_n2_call
}

kitLevelList_n2_call : Call {
    component = kitItem
    arguments = [kitLevelList_n2_a_id]
    slots = [kitLevelList_n2_children]
}

kitLevelList_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "level"
}

kitLevelList_n2_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n3, kitLevelList_n4, kitLevelList_n5, kitLevelList_n7, kitLevelList_n9]
}

kitLevelList_n3 : Body {
    form = Call
    call = kitLevelList_n3_call
}

kitLevelList_n3_call : Call {
    component = kitLabel
    arguments = [kitLevelList_n3_a_id]
    slots = [kitLevelList_n3_children]
}

kitLevelList_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "number"
}

kitLevelList_n3_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n3_text]
}

kitLevelList_n3_text : Body {
    form = TextRuns
    runs = kitLevelList_n3_runs
}

kitLevelList_n3_runs : TextRuns {
    runs = [kitLevelList_n3_r0, kitLevelList_n3_r1, kitLevelList_n3_r2]
}

kitLevelList_n3_r0 : Run {
    form = Binding
    binding = kitLevelList_n3_r0_v
}

kitLevelList_n3_r0_v : Binding {
    expression = "levelLabel"
    dependencies = ["levelLabel"]
}

kitLevelList_n3_r1 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n3_r2 : Run {
    form = Binding
    binding = kitLevelList_n3_r2_v
}

kitLevelList_n3_r2_v : Binding {
    expression = "l.level"
    dependencies = ["l.level"]
}

kitLevelList_n4 : Body {
    form = Call
    call = kitLevelList_n4_call
}

kitLevelList_n4_call : Call {
    component = kitParagraph
    arguments = [kitLevelList_n4_a_id]
    slots = [kitLevelList_n4_children]
}

kitLevelList_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitLevelList_n4_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n4_text]
}

kitLevelList_n4_text : Body {
    form = TextRuns
    runs = kitLevelList_n4_runs
}

kitLevelList_n4_runs : TextRuns {
    runs = [kitLevelList_n4_r0]
}

kitLevelList_n4_r0 : Run {
    form = Binding
    binding = kitLevelList_n4_r0_v
}

kitLevelList_n4_r0_v : Binding {
    expression = "l.system.name"
    dependencies = ["l.system.name"]
}

kitLevelList_n5 : Body {
    form = Choose
    choose = kitLevelList_n5_choose
}

kitLevelList_n5_choose : Choose {
    predicate = kitLevelList_n5_test
    thenBody = kitLevelList_n6
}

kitLevelList_n5_test : Binding {
    expression = "present(l.refines)"
    resultType = "Bool"
    dependencies = ["l.refines"]
}

kitLevelList_n6 : Body {
    form = Call
    call = kitLevelList_n6_call
}

kitLevelList_n6_call : Call {
    component = kitParagraph
    arguments = [kitLevelList_n6_a_id]
    slots = [kitLevelList_n6_children]
}

kitLevelList_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refines"
}

kitLevelList_n6_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n6_text]
}

kitLevelList_n6_text : Body {
    form = TextRuns
    runs = kitLevelList_n6_runs
}

kitLevelList_n6_runs : TextRuns {
    runs = [kitLevelList_n6_r0, kitLevelList_n6_r1, kitLevelList_n6_r2]
}

kitLevelList_n6_r0 : Run {
    form = Binding
    binding = kitLevelList_n6_r0_v
}

kitLevelList_n6_r0_v : Binding {
    expression = "refinesLabel"
    dependencies = ["refinesLabel"]
}

kitLevelList_n6_r1 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n6_r2 : Run {
    form = Binding
    binding = kitLevelList_n6_r2_v
}

kitLevelList_n6_r2_v : Binding {
    expression = "l.refines"
    dependencies = ["l.refines"]
}

kitLevelList_n7 : Body {
    form = Choose
    choose = kitLevelList_n7_choose
}

kitLevelList_n7_choose : Choose {
    predicate = kitLevelList_n7_test
    thenBody = kitLevelList_n8
}

kitLevelList_n7_test : Binding {
    expression = "present(l.part)"
    resultType = "Bool"
    dependencies = ["l.part"]
}

kitLevelList_n8 : Body {
    form = Call
    call = kitLevelList_n8_call
}

kitLevelList_n8_call : Call {
    component = kitParagraph
    arguments = [kitLevelList_n8_a_id]
    slots = [kitLevelList_n8_children]
}

kitLevelList_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "part"
}

kitLevelList_n8_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n8_text]
}

kitLevelList_n8_text : Body {
    form = TextRuns
    runs = kitLevelList_n8_runs
}

kitLevelList_n8_runs : TextRuns {
    runs = [kitLevelList_n8_r0, kitLevelList_n8_r1, kitLevelList_n8_r2]
}

kitLevelList_n8_r0 : Run {
    form = Binding
    binding = kitLevelList_n8_r0_v
}

kitLevelList_n8_r0_v : Binding {
    expression = "partLabel"
    dependencies = ["partLabel"]
}

kitLevelList_n8_r1 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n8_r2 : Run {
    form = Binding
    binding = kitLevelList_n8_r2_v
}

kitLevelList_n8_r2_v : Binding {
    expression = "l.part"
    dependencies = ["l.part"]
}

kitLevelList_n9 : Body {
    form = Choose
    choose = kitLevelList_n9_choose
}

kitLevelList_n9_choose : Choose {
    predicate = kitLevelList_n9_test
    thenBody = kitLevelList_n10
    elseBody = kitLevelList_n11
}

kitLevelList_n9_test : Binding {
    expression = "present(l.increase)"
    resultType = "Bool"
    dependencies = ["l.increase"]
}

kitLevelList_n10 : Body {
    form = Call
    call = kitLevelList_n10_call
}

kitLevelList_n10_call : Call {
    component = kitParagraph
    arguments = [kitLevelList_n10_a_id]
    slots = [kitLevelList_n10_children]
}

kitLevelList_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "detail"
}

kitLevelList_n10_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n10_text]
}

kitLevelList_n10_text : Body {
    form = TextRuns
    runs = kitLevelList_n10_runs
}

kitLevelList_n10_runs : TextRuns {
    runs = [kitLevelList_n10_r0, kitLevelList_n10_r1, kitLevelList_n10_r2, kitLevelList_n10_r3, kitLevelList_n10_r4, kitLevelList_n10_r5, kitLevelList_n10_r6]
}

kitLevelList_n10_r0 : Run {
    form = Binding
    binding = kitLevelList_n10_r0_v
}

kitLevelList_n10_r0_v : Binding {
    expression = "detailLabel"
    dependencies = ["detailLabel"]
}

kitLevelList_n10_r1 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n10_r2 : Run {
    form = Binding
    binding = kitLevelList_n10_r2_v
}

kitLevelList_n10_r2_v : Binding {
    expression = "l.fidelity.detail"
    dependencies = ["l.fidelity.detail"]
}

kitLevelList_n10_r3 : Run {
    form = Literal
    literal = ", "
}

kitLevelList_n10_r4 : Run {
    form = Binding
    binding = kitLevelList_n10_r4_v
}

kitLevelList_n10_r4_v : Binding {
    expression = "addedLabel"
    dependencies = ["addedLabel"]
}

kitLevelList_n10_r5 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n10_r6 : Run {
    form = Binding
    binding = kitLevelList_n10_r6_v
}

kitLevelList_n10_r6_v : Binding {
    expression = "l.increase.detail"
    dependencies = ["l.increase.detail"]
}

kitLevelList_n11 : Body {
    form = Call
    call = kitLevelList_n11_call
}

kitLevelList_n11_call : Call {
    component = kitParagraph
    arguments = [kitLevelList_n11_a_id]
    slots = [kitLevelList_n11_children]
}

kitLevelList_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "own"
}

kitLevelList_n11_children : SlotFill {
    slot = "children"
    content = [kitLevelList_n11_text]
}

kitLevelList_n11_text : Body {
    form = TextRuns
    runs = kitLevelList_n11_runs
}

kitLevelList_n11_runs : TextRuns {
    runs = [kitLevelList_n11_r0, kitLevelList_n11_r1, kitLevelList_n11_r2]
}

kitLevelList_n11_r0 : Run {
    form = Binding
    binding = kitLevelList_n11_r0_v
}

kitLevelList_n11_r0_v : Binding {
    expression = "detailLabel"
    dependencies = ["detailLabel"]
}

kitLevelList_n11_r1 : Run {
    form = Literal
    literal = " "
}

kitLevelList_n11_r2 : Run {
    form = Binding
    binding = kitLevelList_n11_r2_v
}

kitLevelList_n11_r2_v : Binding {
    expression = "l.fidelity.detail"
    dependencies = ["l.fidelity.detail"]
}
