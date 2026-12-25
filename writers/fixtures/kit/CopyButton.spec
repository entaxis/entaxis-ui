spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A button that copies a text, such as a command, and says beside it that it did. Where the browser does not let the page copy, refusedMessage says so with the text, so that the reader can take it by hand. label, when given, is its accessible name in place of its text; it may be left out.
kitCopyButton : Component {
    symbol = "CopyButton"
    parameters = [kitCopyButton_p_id, kitCopyButton_p_value, kitCopyButton_p_label, kitCopyButton_p_copiedMessage, kitCopyButton_p_refusedMessage]
    slots = [kitCopyButton_s_children]
    body = kitCopyButton_n0
}

kitCopyButton_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCopyButton_p_value : Parameter {
    name = "value"
    valueType = "Text"
}

kitCopyButton_p_label : Parameter {
    name = "label"
    valueType = "Option<Text>"
}

kitCopyButton_p_copiedMessage : Parameter {
    name = "copiedMessage"
    valueType = "Text"
    default = "Copied"
}

kitCopyButton_p_refusedMessage : Parameter {
    name = "refusedMessage"
    valueType = "Text"
    default = "Not copied: {text}"
}

kitCopyButton_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCopyButton_n0 : Body {
    form = Element
    element = kitCopyButton_n0_el
}

kitCopyButton_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitCopyButton_n0_id
    text = kitCopyButton_n0_runs
    value = kitCopyButton_n0_value
    appearance = kitCopyButton_n0_app
    semantics = kitCopyButton_n0_sem
}

kitCopyButton_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCopyButton_n0_runs : TextRuns {
    runs = [kitCopyButton_n0_r0]
}

kitCopyButton_n0_r0 : Run {
    form = SlotRef
    slot = kitCopyButton_n0_r0_slot
}

kitCopyButton_n0_r0_slot : SlotRef {
    name = "children"
}

kitCopyButton_n0_value : TextRuns {
    runs = [kitCopyButton_n0_value_r0]
}

kitCopyButton_n0_value_r0 : Run {
    form = Binding
    binding = kitCopyButton_n0_value_r0_v
}

kitCopyButton_n0_value_r0_v : Binding {
    expression = "value"
    dependencies = ["value"]
}

kitCopyButton_n0_app : Appearance {
    variant = kitCopyButton_n0_variant
}

kitCopyButton_n0_variant : TextRuns {
    runs = [kitCopyButton_n0_variant_r0]
}

kitCopyButton_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-copy"
}

kitCopyButton_n0_sem : Semantics {
    role = Button
    control = CopyButton
    label = kitCopyButton_n0_label
    messages = [kitCopyButton_n0_copiedMessage, kitCopyButton_n0_refusedMessage]
}

kitCopyButton_n0_copiedMessage : MessageText {
    code = "copied"
    text = kitCopyButton_n0_copiedMessage_text
}

kitCopyButton_n0_copiedMessage_text : TextRuns {
    runs = [kitCopyButton_n0_copiedMessage_text_r0]
}

kitCopyButton_n0_copiedMessage_text_r0 : Run {
    form = Binding
    binding = kitCopyButton_n0_copiedMessage_text_r0_v
}

kitCopyButton_n0_copiedMessage_text_r0_v : Binding {
    expression = "copiedMessage"
    dependencies = ["copiedMessage"]
}

kitCopyButton_n0_refusedMessage : MessageText {
    code = "refused"
    text = kitCopyButton_n0_refusedMessage_text
}

kitCopyButton_n0_refusedMessage_text : TextRuns {
    runs = [kitCopyButton_n0_refusedMessage_text_r0]
}

kitCopyButton_n0_refusedMessage_text_r0 : Run {
    form = Binding
    binding = kitCopyButton_n0_refusedMessage_text_r0_v
}

kitCopyButton_n0_refusedMessage_text_r0_v : Binding {
    expression = "refusedMessage"
    dependencies = ["refusedMessage"]
}

kitCopyButton_n0_label : TextRuns {
    runs = [kitCopyButton_n0_label_r0]
}

kitCopyButton_n0_label_r0 : Run {
    form = Binding
    binding = kitCopyButton_n0_label_r0_v
}

kitCopyButton_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
