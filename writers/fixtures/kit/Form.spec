spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A form that submits the action its call binds with onSubmit, in the scope its call names with as, or with onChange in place of onSubmit sends it as the person changes an entry, one request at a time and the last change always; its content gives its fields and a SubmitButton and may show the scope's answer, error and note, and the messages of a failed submission name its status, code, reason or detail.
kitForm : Component {
    symbol = "Form"
    parameters = [kitForm_p_id, kitForm_p_label, kitForm_p_httpMessage, kitForm_p_httpTextMessage, kitForm_p_httpEmptyMessage, kitForm_p_networkMessage, kitForm_p_answerMessage, kitForm_p_inputMessage, kitForm_p_timeoutMessage, kitForm_p_unknownMessage, kitForm_p_repeatedMessage]
    slots = [kitForm_s_children]
    body = kitForm_n0
}

kitForm_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitForm_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitForm_p_httpMessage : Parameter {
    name = "httpMessage"
    valueType = "Text"
    default = "HTTP {status}: {code}: {error}"
}

kitForm_p_httpTextMessage : Parameter {
    name = "httpTextMessage"
    valueType = "Text"
    default = "HTTP {status}: {text}"
}

kitForm_p_httpEmptyMessage : Parameter {
    name = "httpEmptyMessage"
    valueType = "Text"
    default = "HTTP {status}"
}

kitForm_p_networkMessage : Parameter {
    name = "networkMessage"
    valueType = "Text"
    default = "network: {reason}"
}

kitForm_p_answerMessage : Parameter {
    name = "answerMessage"
    valueType = "Text"
    default = "bad answer: {detail}"
}

kitForm_p_inputMessage : Parameter {
    name = "inputMessage"
    valueType = "Text"
    default = "bad input: {detail}"
}

kitForm_p_timeoutMessage : Parameter {
    name = "timeoutMessage"
    valueType = "Text"
    default = "no answer; the outcome is unknown"
}

kitForm_p_unknownMessage : Parameter {
    name = "unknownMessage"
    valueType = "Text"
    default = "It is not known whether the request took effect; check the state before you send it again"
}

kitForm_p_repeatedMessage : Parameter {
    name = "repeatedMessage"
    valueType = "Text"
    default = "The request from before was answered"
}

kitForm_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitForm_n0 : Body {
    form = Element
    element = kitForm_n0_el
}

kitForm_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitForm_n0_id
    appearance = kitForm_n0_app
    semantics = kitForm_n0_sem
    children = [kitForm_n1]
}

kitForm_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitForm_n0_app : Appearance {
    variant = kitForm_n0_variant
}

kitForm_n0_variant : TextRuns {
    runs = [kitForm_n0_variant_r0]
}

kitForm_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

kitForm_n0_sem : Semantics {
    role = Group
    control = Form
    label = kitForm_n0_label
    messages = [kitForm_n0_httpMessage, kitForm_n0_httpTextMessage, kitForm_n0_httpEmptyMessage, kitForm_n0_networkMessage, kitForm_n0_answerMessage, kitForm_n0_inputMessage, kitForm_n0_timeoutMessage, kitForm_n0_unknownMessage, kitForm_n0_repeatedMessage]
}

kitForm_n0_httpMessage : MessageText {
    code = "http"
    text = kitForm_n0_httpMessage_text
}

kitForm_n0_httpMessage_text : TextRuns {
    runs = [kitForm_n0_httpMessage_text_r0]
}

kitForm_n0_httpMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_httpMessage_text_r0_v
}

kitForm_n0_httpMessage_text_r0_v : Binding {
    expression = "httpMessage"
    dependencies = ["httpMessage"]
}

kitForm_n0_httpTextMessage : MessageText {
    code = "httpText"
    text = kitForm_n0_httpTextMessage_text
}

kitForm_n0_httpTextMessage_text : TextRuns {
    runs = [kitForm_n0_httpTextMessage_text_r0]
}

kitForm_n0_httpTextMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_httpTextMessage_text_r0_v
}

kitForm_n0_httpTextMessage_text_r0_v : Binding {
    expression = "httpTextMessage"
    dependencies = ["httpTextMessage"]
}

kitForm_n0_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = kitForm_n0_httpEmptyMessage_text
}

kitForm_n0_httpEmptyMessage_text : TextRuns {
    runs = [kitForm_n0_httpEmptyMessage_text_r0]
}

kitForm_n0_httpEmptyMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_httpEmptyMessage_text_r0_v
}

kitForm_n0_httpEmptyMessage_text_r0_v : Binding {
    expression = "httpEmptyMessage"
    dependencies = ["httpEmptyMessage"]
}

kitForm_n0_networkMessage : MessageText {
    code = "network"
    text = kitForm_n0_networkMessage_text
}

kitForm_n0_networkMessage_text : TextRuns {
    runs = [kitForm_n0_networkMessage_text_r0]
}

kitForm_n0_networkMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_networkMessage_text_r0_v
}

kitForm_n0_networkMessage_text_r0_v : Binding {
    expression = "networkMessage"
    dependencies = ["networkMessage"]
}

kitForm_n0_answerMessage : MessageText {
    code = "answer"
    text = kitForm_n0_answerMessage_text
}

kitForm_n0_answerMessage_text : TextRuns {
    runs = [kitForm_n0_answerMessage_text_r0]
}

kitForm_n0_answerMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_answerMessage_text_r0_v
}

kitForm_n0_answerMessage_text_r0_v : Binding {
    expression = "answerMessage"
    dependencies = ["answerMessage"]
}

kitForm_n0_inputMessage : MessageText {
    code = "input"
    text = kitForm_n0_inputMessage_text
}

kitForm_n0_inputMessage_text : TextRuns {
    runs = [kitForm_n0_inputMessage_text_r0]
}

kitForm_n0_inputMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_inputMessage_text_r0_v
}

kitForm_n0_inputMessage_text_r0_v : Binding {
    expression = "inputMessage"
    dependencies = ["inputMessage"]
}

kitForm_n0_timeoutMessage : MessageText {
    code = "timeout"
    text = kitForm_n0_timeoutMessage_text
}

kitForm_n0_timeoutMessage_text : TextRuns {
    runs = [kitForm_n0_timeoutMessage_text_r0]
}

kitForm_n0_timeoutMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_timeoutMessage_text_r0_v
}

kitForm_n0_timeoutMessage_text_r0_v : Binding {
    expression = "timeoutMessage"
    dependencies = ["timeoutMessage"]
}

kitForm_n0_unknownMessage : MessageText {
    code = "unknown"
    text = kitForm_n0_unknownMessage_text
}

kitForm_n0_unknownMessage_text : TextRuns {
    runs = [kitForm_n0_unknownMessage_text_r0]
}

kitForm_n0_unknownMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_unknownMessage_text_r0_v
}

kitForm_n0_unknownMessage_text_r0_v : Binding {
    expression = "unknownMessage"
    dependencies = ["unknownMessage"]
}

kitForm_n0_repeatedMessage : MessageText {
    code = "repeated"
    text = kitForm_n0_repeatedMessage_text
}

kitForm_n0_repeatedMessage_text : TextRuns {
    runs = [kitForm_n0_repeatedMessage_text_r0]
}

kitForm_n0_repeatedMessage_text_r0 : Run {
    form = Binding
    binding = kitForm_n0_repeatedMessage_text_r0_v
}

kitForm_n0_repeatedMessage_text_r0_v : Binding {
    expression = "repeatedMessage"
    dependencies = ["repeatedMessage"]
}

kitForm_n0_label : TextRuns {
    runs = [kitForm_n0_label_r0]
}

kitForm_n0_label_r0 : Run {
    form = Binding
    binding = kitForm_n0_label_r0_v
}

kitForm_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitForm_n1 : Body {
    form = SlotRef
    slot = kitForm_n1_slot
}

kitForm_n1_slot : SlotRef {
    name = "children"
}
