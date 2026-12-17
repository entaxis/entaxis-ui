spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A single-line field for a decimal number, which always needs one, written as digits with an optional point and at most nine digits after it; the draft holds its canonical numeral under its form key. Put the instructions in the body; the messages name an entry it does not take, by its label and the entry.
kitDecimalField : Component {
    symbol = "DecimalField"
    parameters = [kitDecimalField_p_id, kitDecimalField_p_name, kitDecimalField_p_label, kitDecimalField_p_emptyMessage, kitDecimalField_p_negativeMessage, kitDecimalField_p_malformedMessage, kitDecimalField_p_fractionMessage, kitDecimalField_p_aboveMessage]
    slots = [kitDecimalField_s_children]
    body = kitDecimalField_n0
}

kitDecimalField_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitDecimalField_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitDecimalField_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitDecimalField_p_emptyMessage : Parameter {
    name = "emptyMessage"
    valueType = "Text"
    default = "{label} holds no decimal; write digits, optionally a point and digits, such as 12.5"
}

kitDecimalField_p_negativeMessage : Parameter {
    name = "negativeMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is negative; a decimal is 0 or more"
}

kitDecimalField_p_malformedMessage : Parameter {
    name = "malformedMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is no decimal; write digits, optionally a point and digits, such as 12.5"
}

kitDecimalField_p_fractionMessage : Parameter {
    name = "fractionMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which has more than {digits} digits after the point"
}

kitDecimalField_p_aboveMessage : Parameter {
    name = "aboveMessage"
    valueType = "Text"
    default = "{label} holds {entry}, which is above {limit}"
}

kitDecimalField_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitDecimalField_n0 : Body {
    form = Element
    element = kitDecimalField_n0_el
}

kitDecimalField_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitDecimalField_n0_id
    text = kitDecimalField_n0_runs
    field = kitDecimalField_n0_name
    appearance = kitDecimalField_n0_app
    semantics = kitDecimalField_n0_sem
}

kitDecimalField_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitDecimalField_n0_runs : TextRuns {
    runs = [kitDecimalField_n0_r0]
}

kitDecimalField_n0_r0 : Run {
    form = SlotRef
    slot = kitDecimalField_n0_r0_slot
}

kitDecimalField_n0_r0_slot : SlotRef {
    name = "children"
}

kitDecimalField_n0_name : TextRuns {
    runs = [kitDecimalField_n0_name_r0]
}

kitDecimalField_n0_name_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_name_r0_v
}

kitDecimalField_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitDecimalField_n0_app : Appearance {
    variant = kitDecimalField_n0_variant
}

kitDecimalField_n0_variant : TextRuns {
    runs = [kitDecimalField_n0_variant_r0]
}

kitDecimalField_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-field"
}

kitDecimalField_n0_sem : Semantics {
    role = Field
    control = DecimalField
    label = kitDecimalField_n0_label
    messages = [kitDecimalField_n0_emptyMessage, kitDecimalField_n0_negativeMessage, kitDecimalField_n0_malformedMessage, kitDecimalField_n0_fractionMessage, kitDecimalField_n0_aboveMessage]
}

kitDecimalField_n0_emptyMessage : MessageText {
    code = "empty"
    text = kitDecimalField_n0_emptyMessage_text
}

kitDecimalField_n0_emptyMessage_text : TextRuns {
    runs = [kitDecimalField_n0_emptyMessage_text_r0]
}

kitDecimalField_n0_emptyMessage_text_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_emptyMessage_text_r0_v
}

kitDecimalField_n0_emptyMessage_text_r0_v : Binding {
    expression = "emptyMessage"
    dependencies = ["emptyMessage"]
}

kitDecimalField_n0_negativeMessage : MessageText {
    code = "negative"
    text = kitDecimalField_n0_negativeMessage_text
}

kitDecimalField_n0_negativeMessage_text : TextRuns {
    runs = [kitDecimalField_n0_negativeMessage_text_r0]
}

kitDecimalField_n0_negativeMessage_text_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_negativeMessage_text_r0_v
}

kitDecimalField_n0_negativeMessage_text_r0_v : Binding {
    expression = "negativeMessage"
    dependencies = ["negativeMessage"]
}

kitDecimalField_n0_malformedMessage : MessageText {
    code = "malformed"
    text = kitDecimalField_n0_malformedMessage_text
}

kitDecimalField_n0_malformedMessage_text : TextRuns {
    runs = [kitDecimalField_n0_malformedMessage_text_r0]
}

kitDecimalField_n0_malformedMessage_text_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_malformedMessage_text_r0_v
}

kitDecimalField_n0_malformedMessage_text_r0_v : Binding {
    expression = "malformedMessage"
    dependencies = ["malformedMessage"]
}

kitDecimalField_n0_fractionMessage : MessageText {
    code = "fraction"
    text = kitDecimalField_n0_fractionMessage_text
}

kitDecimalField_n0_fractionMessage_text : TextRuns {
    runs = [kitDecimalField_n0_fractionMessage_text_r0]
}

kitDecimalField_n0_fractionMessage_text_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_fractionMessage_text_r0_v
}

kitDecimalField_n0_fractionMessage_text_r0_v : Binding {
    expression = "fractionMessage"
    dependencies = ["fractionMessage"]
}

kitDecimalField_n0_aboveMessage : MessageText {
    code = "above"
    text = kitDecimalField_n0_aboveMessage_text
}

kitDecimalField_n0_aboveMessage_text : TextRuns {
    runs = [kitDecimalField_n0_aboveMessage_text_r0]
}

kitDecimalField_n0_aboveMessage_text_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_aboveMessage_text_r0_v
}

kitDecimalField_n0_aboveMessage_text_r0_v : Binding {
    expression = "aboveMessage"
    dependencies = ["aboveMessage"]
}

kitDecimalField_n0_label : TextRuns {
    runs = [kitDecimalField_n0_label_r0]
}

kitDecimalField_n0_label_r0 : Run {
    form = Binding
    binding = kitDecimalField_n0_label_r0_v
}

kitDecimalField_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
