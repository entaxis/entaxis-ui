spec 0.1

package ui::kit

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The quantities a level rolls up over its parts, as a table - each with its value here, the budget of the level above, and whether it stays within it, as a badge.
kitRollUpTable : Component {
    symbol = "RollUpTable"
    parameters = [kitRollUpTable_p_id, kitRollUpTable_p_label, kitRollUpTable_p_quantities, kitRollUpTable_p_quantityHeading, kitRollUpTable_p_valueHeading, kitRollUpTable_p_budgetHeading, kitRollUpTable_p_withinHeading, kitRollUpTable_p_withinLabel, kitRollUpTable_p_overLabel, kitRollUpTable_p_emptyMessage]
    body = kitRollUpTable_n0
}

kitRollUpTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRollUpTable_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitRollUpTable_p_quantities : Parameter {
    name = "quantities"
    valueType = "List<ui::RolledUp>"
}

kitRollUpTable_p_quantityHeading : Parameter {
    name = "quantityHeading"
    valueType = "Text"
    default = "Quantity"
}

kitRollUpTable_p_valueHeading : Parameter {
    name = "valueHeading"
    valueType = "Text"
    default = "Here"
}

kitRollUpTable_p_budgetHeading : Parameter {
    name = "budgetHeading"
    valueType = "Text"
    default = "Budget above"
}

kitRollUpTable_p_withinHeading : Parameter {
    name = "withinHeading"
    valueType = "Text"
    default = "Held"
}

kitRollUpTable_p_withinLabel : Parameter {
    name = "withinLabel"
    valueType = "Text"
    default = "within"
}

kitRollUpTable_p_overLabel : Parameter {
    name = "overLabel"
    valueType = "Text"
    default = "over"
}

kitRollUpTable_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "Nothing is rolled up"
}

kitRollUpTable_n0 : Body {
    form = Element
    element = kitRollUpTable_n0_el
}

kitRollUpTable_n0_el : Element {
    id = "n0"
    kind = Table
    anchor = kitRollUpTable_n0_id
    semantics = kitRollUpTable_n0_sem
    children = [kitRollUpTable_n1, kitRollUpTable_n6]
}

kitRollUpTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRollUpTable_n0_sem : Semantics {
    label = kitRollUpTable_n0_label
    messages = [kitRollUpTable_n0_emptyMessage]
}

kitRollUpTable_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitRollUpTable_n0_emptyMessage_text
}

kitRollUpTable_n0_emptyMessage_text : TextRuns {
    runs = [kitRollUpTable_n0_emptyMessage_text_r0]
}

kitRollUpTable_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n0_emptyMessage_text_r0_v
}

kitRollUpTable_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitRollUpTable_n0_label : TextRuns {
    runs = [kitRollUpTable_n0_label_r0]
}

kitRollUpTable_n0_label_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n0_label_r0_v
}

kitRollUpTable_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitRollUpTable_n1 : Body {
    form = Element
    element = kitRollUpTable_n1_el
}

kitRollUpTable_n1_el : Element {
    id = "head"
    kind = TableRow
    children = [kitRollUpTable_n2, kitRollUpTable_n3, kitRollUpTable_n4, kitRollUpTable_n5]
}

kitRollUpTable_n2 : Body {
    form = Call
    call = kitRollUpTable_n2_call
}

kitRollUpTable_n2_call : Call {
    component = kitTableHeader
    arguments = [kitRollUpTable_n2_a_id]
    slots = [kitRollUpTable_n2_children]
}

kitRollUpTable_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "quantity"
}

kitRollUpTable_n2_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n2_text]
}

kitRollUpTable_n2_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n2_runs
}

kitRollUpTable_n2_runs : TextRuns {
    runs = [kitRollUpTable_n2_r0]
}

kitRollUpTable_n2_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n2_r0_v
}

kitRollUpTable_n2_r0_v : Binding {
    expression = "quantityHeading"
    dependencies = ["quantityHeading"]
}

kitRollUpTable_n3 : Body {
    form = Call
    call = kitRollUpTable_n3_call
}

kitRollUpTable_n3_call : Call {
    component = kitTableHeader
    arguments = [kitRollUpTable_n3_a_id]
    slots = [kitRollUpTable_n3_children]
}

kitRollUpTable_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

kitRollUpTable_n3_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n3_text]
}

kitRollUpTable_n3_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n3_runs
}

kitRollUpTable_n3_runs : TextRuns {
    runs = [kitRollUpTable_n3_r0]
}

kitRollUpTable_n3_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n3_r0_v
}

kitRollUpTable_n3_r0_v : Binding {
    expression = "valueHeading"
    dependencies = ["valueHeading"]
}

kitRollUpTable_n4 : Body {
    form = Call
    call = kitRollUpTable_n4_call
}

kitRollUpTable_n4_call : Call {
    component = kitTableHeader
    arguments = [kitRollUpTable_n4_a_id]
    slots = [kitRollUpTable_n4_children]
}

kitRollUpTable_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "budget"
}

kitRollUpTable_n4_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n4_text]
}

kitRollUpTable_n4_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n4_runs
}

kitRollUpTable_n4_runs : TextRuns {
    runs = [kitRollUpTable_n4_r0]
}

kitRollUpTable_n4_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n4_r0_v
}

kitRollUpTable_n4_r0_v : Binding {
    expression = "budgetHeading"
    dependencies = ["budgetHeading"]
}

kitRollUpTable_n5 : Body {
    form = Call
    call = kitRollUpTable_n5_call
}

kitRollUpTable_n5_call : Call {
    component = kitTableHeader
    arguments = [kitRollUpTable_n5_a_id]
    slots = [kitRollUpTable_n5_children]
}

kitRollUpTable_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "within"
}

kitRollUpTable_n5_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n5_text]
}

kitRollUpTable_n5_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n5_runs
}

kitRollUpTable_n5_runs : TextRuns {
    runs = [kitRollUpTable_n5_r0]
}

kitRollUpTable_n5_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n5_r0_v
}

kitRollUpTable_n5_r0_v : Binding {
    expression = "withinHeading"
    dependencies = ["withinHeading"]
}

kitRollUpTable_n6 : Body {
    form = Repeat
    repeat = kitRollUpTable_n6_repeat
}

kitRollUpTable_n6_repeat : Repeat {
    collection = kitRollUpTable_n6_of
    item = "q"
    key = kitRollUpTable_key_h
    body = kitRollUpTable_n7
}

kitRollUpTable_n6_of : Binding {
    expression = "quantities"
    resultType = "List"
    dependencies = ["quantities"]
}

kitRollUpTable_key_h : Binding {
    expression = "q.quantity"
    dependencies = ["q.quantity"]
}

kitRollUpTable_n7 : Body {
    form = Element
    element = kitRollUpTable_n7_el
}

kitRollUpTable_n7_el : Element {
    id = "quantity"
    kind = TableRow
    children = [kitRollUpTable_n8, kitRollUpTable_n9, kitRollUpTable_n10, kitRollUpTable_n11]
}

kitRollUpTable_n8 : Body {
    form = Call
    call = kitRollUpTable_n8_call
}

kitRollUpTable_n8_call : Call {
    component = kitTableHeader
    arguments = [kitRollUpTable_n8_a_id]
    slots = [kitRollUpTable_n8_children]
}

kitRollUpTable_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitRollUpTable_n8_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n8_text]
}

kitRollUpTable_n8_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n8_runs
}

kitRollUpTable_n8_runs : TextRuns {
    runs = [kitRollUpTable_n8_r0]
}

kitRollUpTable_n8_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n8_r0_v
}

kitRollUpTable_n8_r0_v : Binding {
    expression = "q.quantity"
    dependencies = ["q.quantity"]
}

kitRollUpTable_n9 : Body {
    form = Call
    call = kitRollUpTable_n9_call
}

kitRollUpTable_n9_call : Call {
    component = kitTableCell
    arguments = [kitRollUpTable_n9_a_id]
    slots = [kitRollUpTable_n9_children]
}

kitRollUpTable_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

kitRollUpTable_n9_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n9_text]
}

kitRollUpTable_n9_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n9_runs
}

kitRollUpTable_n9_runs : TextRuns {
    runs = [kitRollUpTable_n9_r0]
}

kitRollUpTable_n9_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n9_r0_v
}

kitRollUpTable_n9_r0_v : Binding {
    expression = "q.value.text"
    dependencies = ["q.value.text"]
}

kitRollUpTable_n10 : Body {
    form = Call
    call = kitRollUpTable_n10_call
}

kitRollUpTable_n10_call : Call {
    component = kitTableCell
    arguments = [kitRollUpTable_n10_a_id]
    slots = [kitRollUpTable_n10_children]
}

kitRollUpTable_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "budget"
}

kitRollUpTable_n10_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n10_text]
}

kitRollUpTable_n10_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n10_runs
}

kitRollUpTable_n10_runs : TextRuns {
    runs = [kitRollUpTable_n10_r0]
}

kitRollUpTable_n10_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n10_r0_v
}

kitRollUpTable_n10_r0_v : Binding {
    expression = "q.budget.text"
    dependencies = ["q.budget.text"]
}

kitRollUpTable_n11 : Body {
    form = Call
    call = kitRollUpTable_n11_call
}

kitRollUpTable_n11_call : Call {
    component = kitTableCell
    arguments = [kitRollUpTable_n11_a_id]
    slots = [kitRollUpTable_n11_children]
}

kitRollUpTable_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "within"
}

kitRollUpTable_n11_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n12]
}

kitRollUpTable_n12 : Body {
    form = Choose
    choose = kitRollUpTable_n12_choose
}

kitRollUpTable_n12_choose : Choose {
    predicate = kitRollUpTable_n12_test
    thenBody = kitRollUpTable_n13
    elseBody = kitRollUpTable_n14
}

kitRollUpTable_n12_test : Binding {
    expression = "q.within"
    resultType = "Bool"
    dependencies = ["q.within"]
}

kitRollUpTable_n13 : Body {
    form = Call
    call = kitRollUpTable_n13_call
}

kitRollUpTable_n13_call : Call {
    component = kitBadge
    arguments = [kitRollUpTable_n13_a_id, kitRollUpTable_n13_a_tone]
    slots = [kitRollUpTable_n13_children]
}

kitRollUpTable_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "held"
}

kitRollUpTable_n13_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "ok"
}

kitRollUpTable_n13_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n13_text]
}

kitRollUpTable_n13_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n13_runs
}

kitRollUpTable_n13_runs : TextRuns {
    runs = [kitRollUpTable_n13_r0]
}

kitRollUpTable_n13_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n13_r0_v
}

kitRollUpTable_n13_r0_v : Binding {
    expression = "withinLabel"
    dependencies = ["withinLabel"]
}

kitRollUpTable_n14 : Body {
    form = Call
    call = kitRollUpTable_n14_call
}

kitRollUpTable_n14_call : Call {
    component = kitBadge
    arguments = [kitRollUpTable_n14_a_id, kitRollUpTable_n14_a_tone]
    slots = [kitRollUpTable_n14_children]
}

kitRollUpTable_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "over"
}

kitRollUpTable_n14_a_tone : Argument {
    parameter = "tone"
    form = Literal
    literal = "error"
}

kitRollUpTable_n14_children : SlotFill {
    slot = "children"
    content = [kitRollUpTable_n14_text]
}

kitRollUpTable_n14_text : Body {
    form = TextRuns
    runs = kitRollUpTable_n14_runs
}

kitRollUpTable_n14_runs : TextRuns {
    runs = [kitRollUpTable_n14_r0]
}

kitRollUpTable_n14_r0 : Run {
    form = Binding
    binding = kitRollUpTable_n14_r0_v
}

kitRollUpTable_n14_r0_v : Binding {
    expression = "overLabel"
    dependencies = ["overLabel"]
}
