spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A single-line field for a whole number of spec-model/2, which always needs one, written as digits after an optional minus, from -9223372036854775808 to 9223372036854775807; the draft holds it exactly under its form key, for a form whose use is on spec-model/2. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
kitIntegerField : Component {
    symbol = "IntegerField"
    parameters = [kitIntegerField_p_id, kitIntegerField_p_name, kitIntegerField_p_label, kitIntegerField_p_emptyMessage, kitIntegerField_p_malformedMessage, kitIntegerField_p_belowMessage, kitIntegerField_p_aboveMessage]
    slots = [kitIntegerField_s_children]
    body = kitIntegerField_n0
}

kitIntegerField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitIntegerField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitIntegerField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitIntegerField_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "{label}: no whole number given; write digits, optionally after a minus, such as -12"
}

kitIntegerField_p_malformedMessage : Parameter {
    name = "malformedMessage"
    valueType = "Text"
    default = "{label}: {entry} is no whole number; write digits, optionally after a minus, such as -12"
}

kitIntegerField_p_belowMessage : Parameter {
    name = "belowMessage"
    valueType = "Text"
    default = "{label}: {entry} is below {limit}"
}

kitIntegerField_p_aboveMessage : Parameter {
    name = "aboveMessage"
    valueType = "Text"
    default = "{label}: {entry} is above {limit}"
}

kitIntegerField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitIntegerField_n0 : Body {
    form = Element
    element = kitIntegerField_n0_el
}

kitIntegerField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitIntegerField_n0_id
    text = kitIntegerField_n0_runs
    field = kitIntegerField_n0_name
    appearance = kitIntegerField_n0_app
    semantics = kitIntegerField_n0_sem
}

kitIntegerField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitIntegerField_n0_runs : TextRuns {
    runs = [kitIntegerField_n0_r0]
}

kitIntegerField_n0_r0 : Run {
    form = SlotRef
    slot = kitIntegerField_n0_r0_slot
}

kitIntegerField_n0_r0_slot : SlotRef {
    name = "children"
}

kitIntegerField_n0_name : TextRuns {
    runs = [kitIntegerField_n0_name_r0]
}

kitIntegerField_n0_name_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_name_r0_v
}

kitIntegerField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitIntegerField_n0_app : Appearance {
    variant = kitIntegerField_n0_variant
}

kitIntegerField_n0_variant : TextRuns {
    runs = [kitIntegerField_n0_variant_r0]
}

kitIntegerField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitIntegerField_n0_sem : Semantics {
    role = Field
    control = IntegerField
    label = kitIntegerField_n0_label
    messages = [kitIntegerField_n0_emptyMessage, kitIntegerField_n0_malformedMessage, kitIntegerField_n0_belowMessage, kitIntegerField_n0_aboveMessage]
}

kitIntegerField_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitIntegerField_n0_emptyMessage_text
}

kitIntegerField_n0_emptyMessage_text : TextRuns {
    runs = [kitIntegerField_n0_emptyMessage_text_r0]
}

kitIntegerField_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_emptyMessage_text_r0_v
}

kitIntegerField_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitIntegerField_n0_malformedMessage : MessageText {
    code = "malformed"
    text = kitIntegerField_n0_malformedMessage_text
}

kitIntegerField_n0_malformedMessage_text : TextRuns {
    runs = [kitIntegerField_n0_malformedMessage_text_r0]
}

kitIntegerField_n0_malformedMessage_text_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_malformedMessage_text_r0_v
}

kitIntegerField_n0_malformedMessage_text_r0_v : Binding {
    expression = "malformedMessage"
    dependencies = ["malformedMessage"]
}

kitIntegerField_n0_belowMessage : MessageText {
    code = "below"
    text = kitIntegerField_n0_belowMessage_text
}

kitIntegerField_n0_belowMessage_text : TextRuns {
    runs = [kitIntegerField_n0_belowMessage_text_r0]
}

kitIntegerField_n0_belowMessage_text_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_belowMessage_text_r0_v
}

kitIntegerField_n0_belowMessage_text_r0_v : Binding {
    expression = "belowMessage"
    dependencies = ["belowMessage"]
}

kitIntegerField_n0_aboveMessage : MessageText {
    code = "above"
    text = kitIntegerField_n0_aboveMessage_text
}

kitIntegerField_n0_aboveMessage_text : TextRuns {
    runs = [kitIntegerField_n0_aboveMessage_text_r0]
}

kitIntegerField_n0_aboveMessage_text_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_aboveMessage_text_r0_v
}

kitIntegerField_n0_aboveMessage_text_r0_v : Binding {
    expression = "aboveMessage"
    dependencies = ["aboveMessage"]
}

kitIntegerField_n0_label : TextRuns {
    runs = [kitIntegerField_n0_label_r0]
}

kitIntegerField_n0_label_r0 : Run {
    form = Binding
    binding = kitIntegerField_n0_label_r0_v
}

kitIntegerField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
