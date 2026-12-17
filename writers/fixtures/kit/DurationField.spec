spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A single-line field for a duration, which always needs one, written as a natural number and its unit ms, s, m or h; the draft holds it in milliseconds under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
kitDurationField : Component {
    symbol = "DurationField"
    parameters = [kitDurationField_p_id, kitDurationField_p_name, kitDurationField_p_label, kitDurationField_p_emptyMessage, kitDurationField_p_negativeMessage, kitDurationField_p_malformedMessage, kitDurationField_p_aboveMessage]
    slots = [kitDurationField_s_children]
    body = kitDurationField_n0
}

kitDurationField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDurationField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitDurationField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitDurationField_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "{label} holds no duration; write a natural number and its unit ms, s, m or h, such as 90m"
}

kitDurationField_p_negativeMessage : Parameter {
    name = "negativeMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is negative; a duration is 0 or more"
}

kitDurationField_p_malformedMessage : Parameter {
    name = "malformedMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is no duration; write a natural number and its unit ms, s, m or h, such as 90m"
}

kitDurationField_p_aboveMessage : Parameter {
    name = "aboveMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is above {limit}"
}

kitDurationField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitDurationField_n0 : Body {
    form = Element
    element = kitDurationField_n0_el
}

kitDurationField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitDurationField_n0_id
    text = kitDurationField_n0_runs
    field = kitDurationField_n0_name
    appearance = kitDurationField_n0_app
    semantics = kitDurationField_n0_sem
}

kitDurationField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDurationField_n0_runs : TextRuns {
    runs = [kitDurationField_n0_r0]
}

kitDurationField_n0_r0 : Run {
    form = SlotRef
    slot = kitDurationField_n0_r0_slot
}

kitDurationField_n0_r0_slot : SlotRef {
    name = "children"
}

kitDurationField_n0_name : TextRuns {
    runs = [kitDurationField_n0_name_r0]
}

kitDurationField_n0_name_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_name_r0_v
}

kitDurationField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitDurationField_n0_app : Appearance {
    variant = kitDurationField_n0_variant
}

kitDurationField_n0_variant : TextRuns {
    runs = [kitDurationField_n0_variant_r0]
}

kitDurationField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitDurationField_n0_sem : Semantics {
    role = Field
    control = DurationField
    label = kitDurationField_n0_label
    messages = [kitDurationField_n0_emptyMessage, kitDurationField_n0_negativeMessage, kitDurationField_n0_malformedMessage, kitDurationField_n0_aboveMessage]
}

kitDurationField_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitDurationField_n0_emptyMessage_text
}

kitDurationField_n0_emptyMessage_text : TextRuns {
    runs = [kitDurationField_n0_emptyMessage_text_r0]
}

kitDurationField_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_emptyMessage_text_r0_v
}

kitDurationField_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitDurationField_n0_negativeMessage : MessageText {
    code = "negative"
    text = kitDurationField_n0_negativeMessage_text
}

kitDurationField_n0_negativeMessage_text : TextRuns {
    runs = [kitDurationField_n0_negativeMessage_text_r0]
}

kitDurationField_n0_negativeMessage_text_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_negativeMessage_text_r0_v
}

kitDurationField_n0_negativeMessage_text_r0_v : Binding {
    expression = "negativeMessage"
    dependencies = ["negativeMessage"]
}

kitDurationField_n0_malformedMessage : MessageText {
    code = "malformed"
    text = kitDurationField_n0_malformedMessage_text
}

kitDurationField_n0_malformedMessage_text : TextRuns {
    runs = [kitDurationField_n0_malformedMessage_text_r0]
}

kitDurationField_n0_malformedMessage_text_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_malformedMessage_text_r0_v
}

kitDurationField_n0_malformedMessage_text_r0_v : Binding {
    expression = "malformedMessage"
    dependencies = ["malformedMessage"]
}

kitDurationField_n0_aboveMessage : MessageText {
    code = "above"
    text = kitDurationField_n0_aboveMessage_text
}

kitDurationField_n0_aboveMessage_text : TextRuns {
    runs = [kitDurationField_n0_aboveMessage_text_r0]
}

kitDurationField_n0_aboveMessage_text_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_aboveMessage_text_r0_v
}

kitDurationField_n0_aboveMessage_text_r0_v : Binding {
    expression = "aboveMessage"
    dependencies = ["aboveMessage"]
}

kitDurationField_n0_label : TextRuns {
    runs = [kitDurationField_n0_label_r0]
}

kitDurationField_n0_label_r0 : Run {
    form = Binding
    binding = kitDurationField_n0_label_r0_v
}

kitDurationField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
