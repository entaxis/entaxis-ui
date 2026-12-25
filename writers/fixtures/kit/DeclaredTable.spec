spec 0.1

package ui::kit

use ui::{Argument, Binding, Body, Call, Component, Element, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The values a system declares, as a table - each what the page calls it, its value with its unit, and the key of the source it cites, empty where it cites none. The page chooses the values and their order in the argument that gives the system.
kitDeclaredTable : Component {
    symbol = "DeclaredTable"
    parameters = [kitDeclaredTable_p_id, kitDeclaredTable_p_label, kitDeclaredTable_p_parameters, kitDeclaredTable_p_nameHeading, kitDeclaredTable_p_valueHeading, kitDeclaredTable_p_sourceHeading, kitDeclaredTable_p_emptyMessage]
    body = kitDeclaredTable_n0
}

kitDeclaredTable_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDeclaredTable_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitDeclaredTable_p_parameters : Parameter {
    name = "parameters"
    valueType = "List<ui::DeclaredParameter>"
}

kitDeclaredTable_p_nameHeading : Parameter {
    name = "nameHeading"
    valueType = "Text"
    default = "Name"
}

kitDeclaredTable_p_valueHeading : Parameter {
    name = "valueHeading"
    valueType = "Text"
    default = "Value"
}

kitDeclaredTable_p_sourceHeading : Parameter {
    name = "sourceHeading"
    valueType = "Text"
    default = "Source"
}

kitDeclaredTable_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "No values"
}

kitDeclaredTable_n0 : Body {
    form = Element
    element = kitDeclaredTable_n0_el
}

kitDeclaredTable_n0_el : Element {
    id = "n0"
    kind = Table
    anchor = kitDeclaredTable_n0_id
    semantics = kitDeclaredTable_n0_sem
    children = [kitDeclaredTable_n1, kitDeclaredTable_n5]
}

kitDeclaredTable_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDeclaredTable_n0_sem : Semantics {
    label = kitDeclaredTable_n0_label
    messages = [kitDeclaredTable_n0_emptyMessage]
}

kitDeclaredTable_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitDeclaredTable_n0_emptyMessage_text
}

kitDeclaredTable_n0_emptyMessage_text : TextRuns {
    runs = [kitDeclaredTable_n0_emptyMessage_text_r0]
}

kitDeclaredTable_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n0_emptyMessage_text_r0_v
}

kitDeclaredTable_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitDeclaredTable_n0_label : TextRuns {
    runs = [kitDeclaredTable_n0_label_r0]
}

kitDeclaredTable_n0_label_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n0_label_r0_v
}

kitDeclaredTable_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitDeclaredTable_n1 : Body {
    form = Element
    element = kitDeclaredTable_n1_el
}

kitDeclaredTable_n1_el : Element {
    id = "head"
    kind = TableRow
    children = [kitDeclaredTable_n2, kitDeclaredTable_n3, kitDeclaredTable_n4]
}

kitDeclaredTable_n2 : Body {
    form = Call
    call = kitDeclaredTable_n2_call
}

kitDeclaredTable_n2_call : Call {
    component = kitTableHeader
    arguments = [kitDeclaredTable_n2_a_id]
    slots = [kitDeclaredTable_n2_children]
}

kitDeclaredTable_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitDeclaredTable_n2_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n2_text]
}

kitDeclaredTable_n2_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n2_runs
}

kitDeclaredTable_n2_runs : TextRuns {
    runs = [kitDeclaredTable_n2_r0]
}

kitDeclaredTable_n2_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n2_r0_v
}

kitDeclaredTable_n2_r0_v : Binding {
    expression = "nameHeading"
    dependencies = ["nameHeading"]
}

kitDeclaredTable_n3 : Body {
    form = Call
    call = kitDeclaredTable_n3_call
}

kitDeclaredTable_n3_call : Call {
    component = kitTableHeader
    arguments = [kitDeclaredTable_n3_a_id]
    slots = [kitDeclaredTable_n3_children]
}

kitDeclaredTable_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

kitDeclaredTable_n3_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n3_text]
}

kitDeclaredTable_n3_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n3_runs
}

kitDeclaredTable_n3_runs : TextRuns {
    runs = [kitDeclaredTable_n3_r0]
}

kitDeclaredTable_n3_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n3_r0_v
}

kitDeclaredTable_n3_r0_v : Binding {
    expression = "valueHeading"
    dependencies = ["valueHeading"]
}

kitDeclaredTable_n4 : Body {
    form = Call
    call = kitDeclaredTable_n4_call
}

kitDeclaredTable_n4_call : Call {
    component = kitTableHeader
    arguments = [kitDeclaredTable_n4_a_id]
    slots = [kitDeclaredTable_n4_children]
}

kitDeclaredTable_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "source"
}

kitDeclaredTable_n4_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n4_text]
}

kitDeclaredTable_n4_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n4_runs
}

kitDeclaredTable_n4_runs : TextRuns {
    runs = [kitDeclaredTable_n4_r0]
}

kitDeclaredTable_n4_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n4_r0_v
}

kitDeclaredTable_n4_r0_v : Binding {
    expression = "sourceHeading"
    dependencies = ["sourceHeading"]
}

kitDeclaredTable_n5 : Body {
    form = Repeat
    repeat = kitDeclaredTable_n5_repeat
}

kitDeclaredTable_n5_repeat : Repeat {
    collection = kitDeclaredTable_n5_of
    item = "p"
    key = kitDeclaredTable_key_g
    body = kitDeclaredTable_n6
}

kitDeclaredTable_n5_of : Binding {
    expression = "parameters"
    resultType = "List"
    dependencies = ["parameters"]
}

kitDeclaredTable_key_g : Binding {
    expression = "p.name"
    dependencies = ["p.name"]
}

kitDeclaredTable_n6 : Body {
    form = Element
    element = kitDeclaredTable_n6_el
}

kitDeclaredTable_n6_el : Element {
    id = "parameter"
    kind = TableRow
    children = [kitDeclaredTable_n7, kitDeclaredTable_n8, kitDeclaredTable_n9]
}

kitDeclaredTable_n7 : Body {
    form = Call
    call = kitDeclaredTable_n7_call
}

kitDeclaredTable_n7_call : Call {
    component = kitTableHeader
    arguments = [kitDeclaredTable_n7_a_id]
    slots = [kitDeclaredTable_n7_children]
}

kitDeclaredTable_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

kitDeclaredTable_n7_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n7_text]
}

kitDeclaredTable_n7_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n7_runs
}

kitDeclaredTable_n7_runs : TextRuns {
    runs = [kitDeclaredTable_n7_r0]
}

kitDeclaredTable_n7_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n7_r0_v
}

kitDeclaredTable_n7_r0_v : Binding {
    expression = "p.label"
    dependencies = ["p.label"]
}

kitDeclaredTable_n8 : Body {
    form = Call
    call = kitDeclaredTable_n8_call
}

kitDeclaredTable_n8_call : Call {
    component = kitTableCell
    arguments = [kitDeclaredTable_n8_a_id]
    slots = [kitDeclaredTable_n8_children]
}

kitDeclaredTable_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

kitDeclaredTable_n8_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n8_text]
}

kitDeclaredTable_n8_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n8_runs
}

kitDeclaredTable_n8_runs : TextRuns {
    runs = [kitDeclaredTable_n8_r0]
}

kitDeclaredTable_n8_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n8_r0_v
}

kitDeclaredTable_n8_r0_v : Binding {
    expression = "p.value.text"
    dependencies = ["p.value.text"]
}

kitDeclaredTable_n9 : Body {
    form = Call
    call = kitDeclaredTable_n9_call
}

kitDeclaredTable_n9_call : Call {
    component = kitTableCell
    arguments = [kitDeclaredTable_n9_a_id]
    slots = [kitDeclaredTable_n9_children]
}

kitDeclaredTable_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "source"
}

kitDeclaredTable_n9_children : SlotFill {
    slot = "children"
    content = [kitDeclaredTable_n9_text]
}

kitDeclaredTable_n9_text : Body {
    form = TextRuns
    runs = kitDeclaredTable_n9_runs
}

kitDeclaredTable_n9_runs : TextRuns {
    runs = [kitDeclaredTable_n9_r0]
}

kitDeclaredTable_n9_r0 : Run {
    form = Binding
    binding = kitDeclaredTable_n9_r0_v
}

kitDeclaredTable_n9_r0_v : Binding {
    expression = "p.source"
    dependencies = ["p.source"]
}
