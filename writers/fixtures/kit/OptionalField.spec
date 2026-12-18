spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# An optional value, absent until the person gives it; then the control in the body, named value, holds it, and the draft holds that value under the form key, or nothing while it is absent. Put the control of the value in the body; valueMessage names the value in a message by the field's label, and missingMessage a value the control does not hold.
kitOptionalField : Component {
    symbol = "OptionalField"
    parameters = [kitOptionalField_p_id, kitOptionalField_p_name, kitOptionalField_p_label, kitOptionalField_p_valueMessage, kitOptionalField_p_missingMessage]
    slots = [kitOptionalField_s_children]
    body = kitOptionalField_n0
}

kitOptionalField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitOptionalField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitOptionalField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitOptionalField_p_valueMessage : Parameter {
    name = "valueMessage"
    valueType = "Text"
    default = "{label} value"
}

kitOptionalField_p_missingMessage : Parameter {
    name = "missingMessage"
    valueType = "Text"
    default = "{label}: no value given"
}

kitOptionalField_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitOptionalField_n0 : Body {
    form = Element
    element = kitOptionalField_n0_el
}

kitOptionalField_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitOptionalField_n0_id
    field = kitOptionalField_n0_name
    appearance = kitOptionalField_n0_app
    semantics = kitOptionalField_n0_sem
    children = [kitOptionalField_n1]
}

kitOptionalField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitOptionalField_n0_name : TextRuns {
    runs = [kitOptionalField_n0_name_r0]
}

kitOptionalField_n0_name_r0 : Run {
    form = Binding
    binding = kitOptionalField_n0_name_r0_v
}

kitOptionalField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitOptionalField_n0_app : Appearance {
    variant = kitOptionalField_n0_variant
}

kitOptionalField_n0_variant : TextRuns {
    runs = [kitOptionalField_n0_variant_r0]
}

kitOptionalField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-optional"
}

kitOptionalField_n0_sem : Semantics {
    role = Group
    control = OptionalField
    label = kitOptionalField_n0_label
    messages = [kitOptionalField_n0_valueMessage, kitOptionalField_n0_missingMessage]
}

kitOptionalField_n0_valueMessage : MessageText {
    code = "value"
    text = kitOptionalField_n0_valueMessage_text
}

kitOptionalField_n0_valueMessage_text : TextRuns {
    runs = [kitOptionalField_n0_valueMessage_text_r0]
}

kitOptionalField_n0_valueMessage_text_r0 : Run {
    form = Binding
    binding = kitOptionalField_n0_valueMessage_text_r0_v
}

kitOptionalField_n0_valueMessage_text_r0_v : Binding {
    expression = "valueMessage"
    dependencies = ["valueMessage"]
}

kitOptionalField_n0_missingMessage : MessageText {
    code = "missing"
    text = kitOptionalField_n0_missingMessage_text
}

kitOptionalField_n0_missingMessage_text : TextRuns {
    runs = [kitOptionalField_n0_missingMessage_text_r0]
}

kitOptionalField_n0_missingMessage_text_r0 : Run {
    form = Binding
    binding = kitOptionalField_n0_missingMessage_text_r0_v
}

kitOptionalField_n0_missingMessage_text_r0_v : Binding {
    expression = "missingMessage"
    dependencies = ["missingMessage"]
}

kitOptionalField_n0_label : TextRuns {
    runs = [kitOptionalField_n0_label_r0]
}

kitOptionalField_n0_label_r0 : Run {
    form = Binding
    binding = kitOptionalField_n0_label_r0_v
}

kitOptionalField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitOptionalField_n1 : Body {
    form = SlotRef
    slot = kitOptionalField_n1_slot
}

kitOptionalField_n1_slot : SlotRef {
    name = "children"
}
