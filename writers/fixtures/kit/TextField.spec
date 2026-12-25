spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A text field, required unless required is false; the draft holds its text under its form key. It has one line, or with rows that many, and then takes line breaks. Put the instructions in the body. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it.
kitTextField : Component {
    symbol = "TextField"
    parameters = [kitTextField_p_id, kitTextField_p_name, kitTextField_p_label, kitTextField_p_required, kitTextField_p_rows, kitTextField_p_initial, kitTextField_p_changedMessage]
    slots = [kitTextField_s_children]
    body = kitTextField_n0
}

kitTextField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTextField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitTextField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitTextField_p_required : Parameter {
    name = "required"
    valueType = "Bool"
}

kitTextField_p_rows : Parameter {
    name = "rows"
    valueType = "Option<Natural>"
}

kitTextField_p_initial : Parameter {
    name = "initial"
    valueType = "Option<Text>"
}

kitTextField_p_changedMessage : Parameter {
    name = "changedMessage"
    valueType = "Text"
    default = "{label}: the text changed on the server since you began editing; your draft is kept"
}

kitTextField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTextField_n0 : Body {
    form = Element
    element = kitTextField_n0_el
}

kitTextField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitTextField_n0_id
    text = kitTextField_n0_runs
    field = kitTextField_n0_name
    required = kitTextField_n0_required
    initial = kitTextField_n0_initial
    rows = kitTextField_n0_rows
    appearance = kitTextField_n0_app
    semantics = kitTextField_n0_sem
}

kitTextField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTextField_n0_runs : TextRuns {
    runs = [kitTextField_n0_r0]
}

kitTextField_n0_r0 : Run {
    form = SlotRef
    slot = kitTextField_n0_r0_slot
}

kitTextField_n0_r0_slot : SlotRef {
    name = "children"
}

kitTextField_n0_name : TextRuns {
    runs = [kitTextField_n0_name_r0]
}

kitTextField_n0_name_r0 : Run {
    form = Binding
    binding = kitTextField_n0_name_r0_v
}

kitTextField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitTextField_n0_required : Binding {
    expression = "required"
    dependencies = ["required"]
}

kitTextField_n0_initial : Binding {
    expression = "initial"
    dependencies = ["initial"]
}

kitTextField_n0_rows : Binding {
    expression = "rows"
    dependencies = ["rows"]
}

kitTextField_n0_app : Appearance {
    variant = kitTextField_n0_variant
}

kitTextField_n0_variant : TextRuns {
    runs = [kitTextField_n0_variant_r0]
}

kitTextField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitTextField_n0_sem : Semantics {
    role = Field
    control = TextField
    label = kitTextField_n0_label
    messages = [kitTextField_n0_changedMessage]
}

kitTextField_n0_changedMessage : MessageText {
    code = "changed"
    text = kitTextField_n0_changedMessage_text
}

kitTextField_n0_changedMessage_text : TextRuns {
    runs = [kitTextField_n0_changedMessage_text_r0]
}

kitTextField_n0_changedMessage_text_r0 : Run {
    form = Binding
    binding = kitTextField_n0_changedMessage_text_r0_v
}

kitTextField_n0_changedMessage_text_r0_v : Binding {
    expression = "changedMessage"
    dependencies = ["changedMessage"]
}

kitTextField_n0_label : TextRuns {
    runs = [kitTextField_n0_label_r0]
}

kitTextField_n0_label_r0 : Run {
    form = Binding
    binding = kitTextField_n0_label_r0_v
}

kitTextField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
