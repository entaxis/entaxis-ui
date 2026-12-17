spec 0.1

package labels

use ui::{Argument, Binding, Body, Call, Component, Parameter, Run, SlotFill, TextRuns}

# A list and a map whose buttons name what they add and remove in German, and a list whose buttons keep the kit's texts; the title keeps its default when the page gives none.
steps : Component {
    symbol = "Steps"
    parameters = [steps_p_title]
    body = steps_n0
}

steps_p_title : Parameter {
    name = "title"
    valueType = "Text"
    default = "Labels"
}

steps_n0 : Body {
    form = Call
    call = steps_n0_call
}

steps_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [steps_n0_a_id]
    slots = [steps_n0_children]
}

steps_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "labels"
}

steps_n0_children : SlotFill {
    slot = "children"
    content = [steps_n1, steps_n2, steps_n4, steps_n7]
}

steps_n1 : Body {
    form = Call
    call = steps_n1_call
}

steps_n1_call : Call {
    component = ui::kit::kitHeading
    arguments = [steps_n1_a_id]
    slots = [steps_n1_children]
}

steps_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

steps_n1_children : SlotFill {
    slot = "children"
    content = [steps_n1_text]
}

steps_n1_text : Body {
    form = TextRuns
    runs = steps_n1_runs
}

steps_n1_runs : TextRuns {
    runs = [steps_n1_r0]
}

steps_n1_r0 : Run {
    form = Binding
    binding = steps_n1_r0_v
}

steps_n1_r0_v : Binding {
    expression = "title"
    dependencies = ["title"]
}

steps_n2 : Body {
    form = Call
    call = steps_n2_call
}

steps_n2_call : Call {
    component = ui::kit::kitListField
    arguments = [steps_n2_a_id, steps_n2_a_name, steps_n2_a_label, steps_n2_a_addLabel, steps_n2_a_removeLabel]
    slots = [steps_n2_children]
}

steps_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

steps_n2_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "steps"
}

steps_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Schritte"
}

steps_n2_a_addLabel : Argument {
    parameter = "addLabel"
    form = Literal
    literal = "Schritt hinzufügen"
}

steps_n2_a_removeLabel : Argument {
    parameter = "removeLabel"
    form = Literal
    literal = "Schritt entfernen"
}

steps_n2_children : SlotFill {
    slot = "children"
    content = [steps_n3]
}

steps_n3 : Body {
    form = Call
    call = steps_n3_call
}

steps_n3_call : Call {
    component = ui::kit::kitTextField
    arguments = [steps_n3_a_id, steps_n3_a_name, steps_n3_a_label, steps_n3_a_required]
    slots = [steps_n3_children]
}

steps_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "step"
}

steps_n3_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "item"
}

steps_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Schritt"
}

steps_n3_a_required : Argument {
    parameter = "required"
    form = Binding
    value = steps_n3_a_required_v
}

steps_n3_a_required_v : Binding {
    expression = "false"
}

steps_n3_children : SlotFill {
    slot = "children"
    content = [steps_n3_text]
}

steps_n3_text : Body {
    form = TextRuns
    runs = steps_n3_runs
}

steps_n3_runs : TextRuns {
    runs = [steps_n3_r0]
}

steps_n3_r0 : Run {
    form = Literal
    literal = "Ein Schritt"
}

steps_n4 : Body {
    form = Call
    call = steps_n4_call
}

steps_n4_call : Call {
    component = ui::kit::kitMapField
    arguments = [steps_n4_a_id, steps_n4_a_name, steps_n4_a_label, steps_n4_a_addLabel, steps_n4_a_removeLabel]
    slots = [steps_n4_children]
}

steps_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "stock"
}

steps_n4_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "stock"
}

steps_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Bestand"
}

steps_n4_a_addLabel : Argument {
    parameter = "addLabel"
    form = Literal
    literal = "Artikel hinzufügen"
}

steps_n4_a_removeLabel : Argument {
    parameter = "removeLabel"
    form = Literal
    literal = "Artikel entfernen"
}

steps_n4_children : SlotFill {
    slot = "children"
    content = [steps_n5, steps_n6]
}

steps_n5 : Body {
    form = Call
    call = steps_n5_call
}

steps_n5_call : Call {
    component = ui::kit::kitTextField
    arguments = [steps_n5_a_id, steps_n5_a_name, steps_n5_a_label, steps_n5_a_required]
    slots = [steps_n5_children]
}

steps_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "article"
}

steps_n5_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "key"
}

steps_n5_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Artikel"
}

steps_n5_a_required : Argument {
    parameter = "required"
    form = Binding
    value = steps_n5_a_required_v
}

steps_n5_a_required_v : Binding {
    expression = "false"
}

steps_n5_children : SlotFill {
    slot = "children"
    content = [steps_n5_text]
}

steps_n5_text : Body {
    form = TextRuns
    runs = steps_n5_runs
}

steps_n5_runs : TextRuns {
    runs = [steps_n5_r0]
}

steps_n5_r0 : Run {
    form = Literal
    literal = "Ein Artikel"
}

steps_n6 : Body {
    form = Call
    call = steps_n6_call
}

steps_n6_call : Call {
    component = ui::kit::kitNaturalField
    arguments = [steps_n6_a_id, steps_n6_a_name, steps_n6_a_label]
    slots = [steps_n6_children]
}

steps_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "count"
}

steps_n6_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "value"
}

steps_n6_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Anzahl"
}

steps_n6_children : SlotFill {
    slot = "children"
    content = [steps_n6_text]
}

steps_n6_text : Body {
    form = TextRuns
    runs = steps_n6_runs
}

steps_n6_runs : TextRuns {
    runs = [steps_n6_r0]
}

steps_n6_r0 : Run {
    form = Literal
    literal = "Eine Anzahl"
}

steps_n7 : Body {
    form = Call
    call = steps_n7_call
}

steps_n7_call : Call {
    component = ui::kit::kitListField
    arguments = [steps_n7_a_id, steps_n7_a_name, steps_n7_a_label]
    slots = [steps_n7_children]
}

steps_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "notes"
}

steps_n7_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "notes"
}

steps_n7_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Notes"
}

steps_n7_children : SlotFill {
    slot = "children"
    content = [steps_n8]
}

steps_n8 : Body {
    form = Call
    call = steps_n8_call
}

steps_n8_call : Call {
    component = ui::kit::kitTextField
    arguments = [steps_n8_a_id, steps_n8_a_name, steps_n8_a_label, steps_n8_a_required]
    slots = [steps_n8_children]
}

steps_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

steps_n8_a_name : Argument {
    parameter = "name"
    form = Literal
    literal = "item"
}

steps_n8_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Note"
}

steps_n8_a_required : Argument {
    parameter = "required"
    form = Binding
    value = steps_n8_a_required_v
}

steps_n8_a_required_v : Binding {
    expression = "false"
}

steps_n8_children : SlotFill {
    slot = "children"
    content = [steps_n8_text]
}

steps_n8_text : Body {
    form = TextRuns
    runs = steps_n8_runs
}

steps_n8_runs : TextRuns {
    runs = [steps_n8_r0]
}

steps_n8_r0 : Run {
    form = Literal
    literal = "A note"
}
