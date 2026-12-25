spec 0.1

package ui::kit

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The quantities of the level above that a level derives again from its own parts, as a table - each with the value it derives, the value declared above, and the difference between them as a badge, toned by whether it stays within the bound of the level. Where the declared value is 0 the difference has no share, and noShareLabel stands there.
kitDerivedTable : Component {
    symbol = "DerivedTable"
    parameters = [kitDerivedTable_p_id, kitDerivedTable_p_label, kitDerivedTable_p_quantities, kitDerivedTable_p_quantityHeading, kitDerivedTable_p_derivedHeading, kitDerivedTable_p_declaredHeading, kitDerivedTable_p_errorHeading, kitDerivedTable_p_noShareLabel, kitDerivedTable_p_emptyMessage]
    body = kitDerivedTable_n0
}

kitDerivedTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDerivedTable_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitDerivedTable_p_quantities : Parameter {
    name = "quantities"
    valueType = "List<ui::Abstracted>"
}

kitDerivedTable_p_quantityHeading : Parameter {
    name = "quantityHeading"
    valueType = "Text"
    default = "Quantity above"
}

kitDerivedTable_p_derivedHeading : Parameter {
    name = "derivedHeading"
    valueType = "Text"
    default = "Derived"
}

kitDerivedTable_p_declaredHeading : Parameter {
    name = "declaredHeading"
    valueType = "Text"
    default = "Declared"
}

kitDerivedTable_p_errorHeading : Parameter {
    name = "errorHeading"
    valueType = "Text"
    default = "Difference"
}

kitDerivedTable_p_noShareLabel : Parameter {
    name = "noShareLabel"
    valueType = "Text"
    default = "no share"
}

kitDerivedTable_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "Nothing is derived again"
}

kitDerivedTable_n0 : Body {
    form = Element
    element = kitDerivedTable_n0_el
}

kitDerivedTable_n0_el : Element {
    id = "n0"
    kind = Table
    anchor = kitDerivedTable_n0_id
    semantics = kitDerivedTable_n0_sem
    children = [kitDerivedTable_n1, kitDerivedTable_n6]
}

kitDerivedTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDerivedTable_n0_sem : Semantics {
    label = kitDerivedTable_n0_label
    messages = [kitDerivedTable_n0_emptyMessage]
}

kitDerivedTable_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitDerivedTable_n0_emptyMessage_text
}

kitDerivedTable_n0_emptyMessage_text : TextRuns {
    runs = [kitDerivedTable_n0_emptyMessage_text_r0]
}

kitDerivedTable_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n0_emptyMessage_text_r0_v
}

kitDerivedTable_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitDerivedTable_n0_label : TextRuns {
    runs = [kitDerivedTable_n0_label_r0]
}

kitDerivedTable_n0_label_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n0_label_r0_v
}

kitDerivedTable_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitDerivedTable_n1 : Body {
    form = Element
    element = kitDerivedTable_n1_el
}

kitDerivedTable_n1_el : Element {
    id = "head"
    kind = TableRow
    children = [kitDerivedTable_n2, kitDerivedTable_n3, kitDerivedTable_n4, kitDerivedTable_n5]
}

kitDerivedTable_n2 : Body {
    form = Call
    call = kitDerivedTable_n2_call
}

kitDerivedTable_n2_call : Call {
    component = kitTableHeader
    arguments = [kitDerivedTable_n2_a_id]
    slots = [kitDerivedTable_n2_children]
}

kitDerivedTable_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "quantity"
}

kitDerivedTable_n2_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n2_text]
}

kitDerivedTable_n2_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n2_runs
}

kitDerivedTable_n2_runs : TextRuns {
    runs = [kitDerivedTable_n2_r0]
}

kitDerivedTable_n2_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n2_r0_v
}

kitDerivedTable_n2_r0_v : Binding {
    expression = "quantityHeading"
    dependencies = ["quantityHeading"]
}

kitDerivedTable_n3 : Body {
    form = Call
    call = kitDerivedTable_n3_call
}

kitDerivedTable_n3_call : Call {
    component = kitTableHeader
    arguments = [kitDerivedTable_n3_a_id]
    slots = [kitDerivedTable_n3_children]
}

kitDerivedTable_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "derived"
}

kitDerivedTable_n3_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n3_text]
}

kitDerivedTable_n3_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n3_runs
}

kitDerivedTable_n3_runs : TextRuns {
    runs = [kitDerivedTable_n3_r0]
}

kitDerivedTable_n3_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n3_r0_v
}

kitDerivedTable_n3_r0_v : Binding {
    expression = "derivedHeading"
    dependencies = ["derivedHeading"]
}

kitDerivedTable_n4 : Body {
    form = Call
    call = kitDerivedTable_n4_call
}

kitDerivedTable_n4_call : Call {
    component = kitTableHeader
    arguments = [kitDerivedTable_n4_a_id]
    slots = [kitDerivedTable_n4_children]
}

kitDerivedTable_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "declared"
}

kitDerivedTable_n4_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n4_text]
}

kitDerivedTable_n4_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n4_runs
}

kitDerivedTable_n4_runs : TextRuns {
    runs = [kitDerivedTable_n4_r0]
}

kitDerivedTable_n4_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n4_r0_v
}

kitDerivedTable_n4_r0_v : Binding {
    expression = "declaredHeading"
    dependencies = ["declaredHeading"]
}

kitDerivedTable_n5 : Body {
    form = Call
    call = kitDerivedTable_n5_call
}

kitDerivedTable_n5_call : Call {
    component = kitTableHeader
    arguments = [kitDerivedTable_n5_a_id]
    slots = [kitDerivedTable_n5_children]
}

kitDerivedTable_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

kitDerivedTable_n5_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n5_text]
}

kitDerivedTable_n5_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n5_runs
}

kitDerivedTable_n5_runs : TextRuns {
    runs = [kitDerivedTable_n5_r0]
}

kitDerivedTable_n5_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n5_r0_v
}

kitDerivedTable_n5_r0_v : Binding {
    expression = "errorHeading"
    dependencies = ["errorHeading"]
}

kitDerivedTable_n6 : Body {
    form = Repeat
    repeat = kitDerivedTable_n6_repeat
}

kitDerivedTable_n6_repeat : Repeat {
    collection = kitDerivedTable_n6_of
    item = "q"
    key = kitDerivedTable_key_h
    body = kitDerivedTable_n7
}

kitDerivedTable_n6_of : Binding {
    expression = "quantities"
    resultType = "List"
    dependencies = ["quantities"]
}

kitDerivedTable_key_h : Binding {
    expression = "q.quantity"
    dependencies = ["q.quantity"]
}

kitDerivedTable_n7 : Body {
    form = Element
    element = kitDerivedTable_n7_el
}

kitDerivedTable_n7_el : Element {
    id = "quantity"
    kind = TableRow
    children = [kitDerivedTable_n8, kitDerivedTable_n9, kitDerivedTable_n10, kitDerivedTable_n11]
}

kitDerivedTable_n8 : Body {
    form = Call
    call = kitDerivedTable_n8_call
}

kitDerivedTable_n8_call : Call {
    component = kitTableHeader
    arguments = [kitDerivedTable_n8_a_id]
    slots = [kitDerivedTable_n8_children]
}

kitDerivedTable_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitDerivedTable_n8_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n8_text]
}

kitDerivedTable_n8_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n8_runs
}

kitDerivedTable_n8_runs : TextRuns {
    runs = [kitDerivedTable_n8_r0]
}

kitDerivedTable_n8_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n8_r0_v
}

kitDerivedTable_n8_r0_v : Binding {
    expression = "q.quantity"
    dependencies = ["q.quantity"]
}

kitDerivedTable_n9 : Body {
    form = Call
    call = kitDerivedTable_n9_call
}

kitDerivedTable_n9_call : Call {
    component = kitTableCell
    arguments = [kitDerivedTable_n9_a_id]
    slots = [kitDerivedTable_n9_children]
}

kitDerivedTable_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "derived"
}

kitDerivedTable_n9_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n9_text]
}

kitDerivedTable_n9_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n9_runs
}

kitDerivedTable_n9_runs : TextRuns {
    runs = [kitDerivedTable_n9_r0]
}

kitDerivedTable_n9_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n9_r0_v
}

kitDerivedTable_n9_r0_v : Binding {
    expression = "q.derived.text"
    dependencies = ["q.derived.text"]
}

kitDerivedTable_n10 : Body {
    form = Call
    call = kitDerivedTable_n10_call
}

kitDerivedTable_n10_call : Call {
    component = kitTableCell
    arguments = [kitDerivedTable_n10_a_id]
    slots = [kitDerivedTable_n10_children]
}

kitDerivedTable_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "declared"
}

kitDerivedTable_n10_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n10_text]
}

kitDerivedTable_n10_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n10_runs
}

kitDerivedTable_n10_runs : TextRuns {
    runs = [kitDerivedTable_n10_r0]
}

kitDerivedTable_n10_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n10_r0_v
}

kitDerivedTable_n10_r0_v : Binding {
    expression = "q.declared.text"
    dependencies = ["q.declared.text"]
}

kitDerivedTable_n11 : Body {
    form = Call
    call = kitDerivedTable_n11_call
}

kitDerivedTable_n11_call : Call {
    component = kitTableCell
    arguments = [kitDerivedTable_n11_a_id]
    slots = [kitDerivedTable_n11_children]
}

kitDerivedTable_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

kitDerivedTable_n11_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n12]
}

kitDerivedTable_n12 : Body {
    form = Choose
    choose = kitDerivedTable_n12_choose
}

kitDerivedTable_n12_choose : Choose {
    predicate = kitDerivedTable_n12_test
    thenBody = kitDerivedTable_n13
    elseBody = kitDerivedTable_n14
}

kitDerivedTable_n12_test : Binding {
    expression = "present(q.error)"
    resultType = "Bool"
    dependencies = ["q.error"]
}

kitDerivedTable_n13 : Body {
    form = Call
    call = kitDerivedTable_n13_call
}

kitDerivedTable_n13_call : Call {
    component = kitBadge
    arguments = [kitDerivedTable_n13_a_id, kitDerivedTable_n13_a_tone, kitDerivedTable_n13_a_tones]
    slots = [kitDerivedTable_n13_children]
}

kitDerivedTable_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "share"
}

kitDerivedTable_n13_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = kitDerivedTable_n13_a_tone_v
}

kitDerivedTable_n13_a_tone_v : Binding {
    expression = "q.within"
    dependencies = ["q.within"]
}

kitDerivedTable_n13_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=ok, *=error"
}

kitDerivedTable_n13_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n13_text]
}

kitDerivedTable_n13_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n13_runs
}

kitDerivedTable_n13_runs : TextRuns {
    runs = [kitDerivedTable_n13_r0]
}

kitDerivedTable_n13_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n13_r0_v
}

kitDerivedTable_n13_r0_v : Binding {
    expression = "q.error.text"
    dependencies = ["q.error.text"]
}

kitDerivedTable_n14 : Body {
    form = Call
    call = kitDerivedTable_n14_call
}

kitDerivedTable_n14_call : Call {
    component = kitBadge
    arguments = [kitDerivedTable_n14_a_id, kitDerivedTable_n14_a_tone, kitDerivedTable_n14_a_tones]
    slots = [kitDerivedTable_n14_children]
}

kitDerivedTable_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "none"
}

kitDerivedTable_n14_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = kitDerivedTable_n14_a_tone_v
}

kitDerivedTable_n14_a_tone_v : Binding {
    expression = "q.within"
    dependencies = ["q.within"]
}

kitDerivedTable_n14_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "true=ok, *=error"
}

kitDerivedTable_n14_children : SlotFill {
    slot = "children"
    content = [kitDerivedTable_n14_text]
}

kitDerivedTable_n14_text : Body {
    form = TextRuns
    runs = kitDerivedTable_n14_runs
}

kitDerivedTable_n14_runs : TextRuns {
    runs = [kitDerivedTable_n14_r0]
}

kitDerivedTable_n14_r0 : Run {
    form = Binding
    binding = kitDerivedTable_n14_r0_v
}

kitDerivedTable_n14_r0_v : Binding {
    expression = "noShareLabel"
    dependencies = ["noShareLabel"]
}
