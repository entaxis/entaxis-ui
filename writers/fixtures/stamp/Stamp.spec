spec 0.1

package stamp

use ui::{Argument, Binding, Body, Call, Component, Parameter, Run, SlotFill, TextRuns}

# A page stamped with the digest of the model it is built from, beside a value of a record of that model.
stamp : Component {
    symbol = "Stamp"
    parameters = [stamp_p_model, stamp_p_note]
    body = stamp_n0
}

stamp_p_model : Parameter {
    name = "model"
    valueType = "ui::Model"
}

stamp_p_note : Parameter {
    name = "note"
    valueType = "notes::Note"
}

stamp_n0 : Body {
    form = Call
    call = stamp_n0_call
}

stamp_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [stamp_n0_a_id]
    slots = [stamp_n0_children]
}

stamp_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stamp"
}

stamp_n0_children : SlotFill {
    slot = "children"
    content = [stamp_n1, stamp_n2]
}

stamp_n1 : Body {
    form = Call
    call = stamp_n1_call
}

stamp_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [stamp_n1_a_id]
    slots = [stamp_n1_children]
}

stamp_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

stamp_n1_children : SlotFill {
    slot = "children"
    content = [stamp_n1_text]
}

stamp_n1_text : Body {
    form = TextRuns
    runs = stamp_n1_runs
}

stamp_n1_runs : TextRuns {
    runs = [stamp_n1_r0]
}

stamp_n1_r0 : Run {
    form = Binding
    binding = stamp_n1_r0_v
}

stamp_n1_r0_v : Binding {
    expression = "note.title"
    dependencies = ["note.title"]
}

stamp_n2 : Body {
    form = Call
    call = stamp_n2_call
}

stamp_n2_call : Call {
    component = ui::kit::kitParagraph
    arguments = [stamp_n2_a_id]
    slots = [stamp_n2_children]
}

stamp_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "digest"
}

stamp_n2_children : SlotFill {
    slot = "children"
    content = [stamp_n2_text]
}

stamp_n2_text : Body {
    form = TextRuns
    runs = stamp_n2_runs
}

stamp_n2_runs : TextRuns {
    runs = [stamp_n2_r0, stamp_n2_r1]
}

stamp_n2_r0 : Run {
    form = Literal
    literal = "Built from the model "
}

stamp_n2_r1 : Run {
    form = Binding
    binding = stamp_n2_r1_v
}

stamp_n2_r1_v : Binding {
    expression = "model.digest"
    dependencies = ["model.digest"]
}
