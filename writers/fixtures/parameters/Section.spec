spec 0.1

package parameters

use ui::{Argument, Binding, Body, Call, Component, Parameter, Run, SlotFill, TextRuns}

# One section under the title its caller passes as a plain text.
section : Component {
    symbol = "Section"
    parameters = [section_p_title]
    body = section_n0
}

section_p_title : Parameter {
    name = "title"
    valueType = "Text"
}

section_n0 : Body {
    form = Call
    call = section_n0_call
}

section_n0_call : Call {
    component = ui::kit::kitCard
    arguments = [section_n0_a_id]
    slots = [section_n0_children]
}

section_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "section"
}

section_n0_children : SlotFill {
    slot = "children"
    content = [section_n1, section_n2]
}

section_n1 : Body {
    form = Call
    call = section_n1_call
}

section_n1_call : Call {
    component = ui::kit::kitSubheading
    arguments = [section_n1_a_id]
    slots = [section_n1_children]
}

section_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

section_n1_children : SlotFill {
    slot = "children"
    content = [section_n1_text]
}

section_n1_text : Body {
    form = TextRuns
    runs = section_n1_runs
}

section_n1_runs : TextRuns {
    runs = [section_n1_r0]
}

section_n1_r0 : Run {
    form = Binding
    binding = section_n1_r0_v
}

section_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

section_n2 : Body {
    form = Call
    call = section_n2_call
}

section_n2_call : Call {
    component = ui::kit::kitCollection
    arguments = [section_n2_a_id, section_n2_a_label]
    slots = [section_n2_children]
}

section_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "items"
}

section_n2_a_label : Argument {
    parameter = "label"
    form = Binding
    value = section_n2_a_label_v
}

section_n2_a_label_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

section_n2_children : SlotFill {
    slot = "children"
    content = [section_n3]
}

section_n3 : Body {
    form = Call
    call = section_n3_call
}

section_n3_call : Call {
    component = ui::kit::kitParagraph
    arguments = [section_n3_a_id]
    slots = [section_n3_children]
}

section_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "empty"
}

section_n3_children : SlotFill {
    slot = "children"
    content = [section_n3_text]
}

section_n3_text : Body {
    form = TextRuns
    runs = section_n3_runs
}

section_n3_runs : TextRuns {
    runs = [section_n3_r0]
}

section_n3_r0 : Run {
    form = Literal
    literal = "Nothing to show"
}
