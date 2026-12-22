spec 0.1

package ui::console

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, EventBinding, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The form of one operation of one instance on spec-service/4, every input as a typed control sent as a value of spec-model/2, then the answer, a trace line of spec-model/2; the messages of a failed submission name its status, code, reason or detail.
eventForm4 : Component {
    symbol = "EventForm4"
    parameters = [eventForm4_p_type, eventForm4_p_instance, eventForm4_p_event]
    body = eventForm4_n0
}

eventForm4_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

eventForm4_p_instance : Parameter {
    name = "instance"
    valueType = "ui::ServiceInstance4"
}

eventForm4_p_event : Parameter {
    name = "event"
    valueType = "ui::ServiceEvent"
}

eventForm4_n0 : Body {
    form = Element
    element = eventForm4_n0_el
}

eventForm4_n0_el : Element {
    id = "event"
    kind = Column
    as = "form"
    appearance = eventForm4_n0_app
    semantics = eventForm4_n0_sem
    events = [eventForm4_n0_submit]
    children = [eventForm4_n1, eventForm4_n4, eventForm4_n6, eventForm4_n7]
}

eventForm4_n0_app : Appearance {
    variant = eventForm4_n0_variant
}

eventForm4_n0_variant : TextRuns {
    runs = [eventForm4_n0_variant_r0]
}

eventForm4_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

eventForm4_n0_sem : Semantics {
    role = Group
    control = Form
    label = eventForm4_n0_label
    messages = [eventForm4_n0_httpMessage, eventForm4_n0_httpTextMessage, eventForm4_n0_httpEmptyMessage, eventForm4_n0_networkMessage, eventForm4_n0_answerMessage, eventForm4_n0_inputMessage, eventForm4_n0_timeoutMessage, eventForm4_n0_unknownMessage, eventForm4_n0_repeatedMessage]
}

eventForm4_n0_httpMessage : MessageText {
    code = "http"
    text = eventForm4_n0_httpMessage_text
}

eventForm4_n0_httpMessage_text : TextRuns {
    runs = [eventForm4_n0_httpMessage_text_r0]
}

eventForm4_n0_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

eventForm4_n0_httpTextMessage : MessageText {
    code = "httpText"
    text = eventForm4_n0_httpTextMessage_text
}

eventForm4_n0_httpTextMessage_text : TextRuns {
    runs = [eventForm4_n0_httpTextMessage_text_r0]
}

eventForm4_n0_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

eventForm4_n0_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = eventForm4_n0_httpEmptyMessage_text
}

eventForm4_n0_httpEmptyMessage_text : TextRuns {
    runs = [eventForm4_n0_httpEmptyMessage_text_r0]
}

eventForm4_n0_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

eventForm4_n0_networkMessage : MessageText {
    code = "network"
    text = eventForm4_n0_networkMessage_text
}

eventForm4_n0_networkMessage_text : TextRuns {
    runs = [eventForm4_n0_networkMessage_text_r0]
}

eventForm4_n0_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

eventForm4_n0_answerMessage : MessageText {
    code = "answer"
    text = eventForm4_n0_answerMessage_text
}

eventForm4_n0_answerMessage_text : TextRuns {
    runs = [eventForm4_n0_answerMessage_text_r0]
}

eventForm4_n0_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

eventForm4_n0_inputMessage : MessageText {
    code = "input"
    text = eventForm4_n0_inputMessage_text
}

eventForm4_n0_inputMessage_text : TextRuns {
    runs = [eventForm4_n0_inputMessage_text_r0]
}

eventForm4_n0_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

eventForm4_n0_timeoutMessage : MessageText {
    code = "timeout"
    text = eventForm4_n0_timeoutMessage_text
}

eventForm4_n0_timeoutMessage_text : TextRuns {
    runs = [eventForm4_n0_timeoutMessage_text_r0]
}

eventForm4_n0_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "no answer; the outcome is unknown"
}

eventForm4_n0_unknownMessage : MessageText {
    code = "unknown"
    text = eventForm4_n0_unknownMessage_text
}

eventForm4_n0_unknownMessage_text : TextRuns {
    runs = [eventForm4_n0_unknownMessage_text_r0]
}

eventForm4_n0_unknownMessage_text_r0 : Run {
    form = Literal
    literal = "It is not known whether the request took effect; check the state before you send it again"
}

eventForm4_n0_repeatedMessage : MessageText {
    code = "repeated"
    text = eventForm4_n0_repeatedMessage_text
}

eventForm4_n0_repeatedMessage_text : TextRuns {
    runs = [eventForm4_n0_repeatedMessage_text_r0]
}

eventForm4_n0_repeatedMessage_text_r0 : Run {
    form = Literal
    literal = "The request from before was answered"
}

eventForm4_n0_label : TextRuns {
    runs = [eventForm4_n0_label_r0]
}

eventForm4_n0_label_r0 : Run {
    form = Binding
    binding = eventForm4_n0_label_r0_v
}

eventForm4_n0_label_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm4_n0_submit : EventBinding {
    event = Submit
    action = fireEvent4
    arguments = [eventForm4_n0_x_path, eventForm4_n0_x_id, eventForm4_n0_x_event, eventForm4_n0_x_args]
    concurrency = Exclusive
}

eventForm4_n0_x_path : Argument {
    parameter = "path"
    form = Binding
    value = eventForm4_n0_x_path_v
}

eventForm4_n0_x_path_v : Binding {
    expression = "event.firePath"
    dependencies = ["event.firePath"]
}

eventForm4_n0_x_id : Argument {
    parameter = "id"
    form = Binding
    value = eventForm4_n0_x_id_v
}

eventForm4_n0_x_id_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

eventForm4_n0_x_event : Argument {
    parameter = "event"
    form = Binding
    value = eventForm4_n0_x_event_v
}

eventForm4_n0_x_event_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm4_n0_x_args : Argument {
    parameter = "args"
    form = Binding
    value = eventForm4_n0_x_args_v
}

eventForm4_n0_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

eventForm4_n1 : Body {
    form = Call
    call = eventForm4_n1_call
}

eventForm4_n1_call : Call {
    component = ui::kit::kitCollection
    arguments = [eventForm4_n1_a_id, eventForm4_n1_a_label]
    slots = [eventForm4_n1_children]
}

eventForm4_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusals"
}

eventForm4_n1_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Refusals"
}

eventForm4_n1_children : SlotFill {
    slot = "children"
    content = [eventForm4_n2]
}

eventForm4_n2 : Body {
    form = Repeat
    repeat = eventForm4_n2_repeat
}

eventForm4_n2_repeat : Repeat {
    collection = eventForm4_n2_of
    item = "refusal"
    key = eventForm_four_key_d
    body = eventForm4_n3
}

eventForm4_n2_of : Binding {
    expression = "event.refusals"
    resultType = "List"
    dependencies = ["event.refusals"]
}

eventForm_four_key_d : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm4_n3 : Body {
    form = Call
    call = eventForm4_n3_call
}

eventForm4_n3_call : Call {
    component = ui::kit::kitBadge
    arguments = [eventForm4_n3_a_id]
    slots = [eventForm4_n3_children]
}

eventForm4_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

eventForm4_n3_children : SlotFill {
    slot = "children"
    content = [eventForm4_n3_text]
}

eventForm4_n3_text : Body {
    form = TextRuns
    runs = eventForm4_n3_runs
}

eventForm4_n3_runs : TextRuns {
    runs = [eventForm4_n3_r0]
}

eventForm4_n3_r0 : Run {
    form = Binding
    binding = eventForm4_n3_r0_v
}

eventForm4_n3_r0_v : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm4_n4 : Body {
    form = Repeat
    repeat = eventForm4_n4_repeat
}

eventForm4_n4_repeat : Repeat {
    collection = eventForm4_n4_of
    item = "input"
    key = eventForm_four_key_f
    body = eventForm4_n5
}

eventForm4_n4_of : Binding {
    expression = "event.inputs"
    resultType = "List"
    dependencies = ["event.inputs"]
}

eventForm_four_key_f : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

eventForm4_n5 : Body {
    form = Call
    call = eventForm4_n5_call
}

eventForm4_n5_call : Call {
    component = inputControl
    arguments = [eventForm4_n5_a_input, eventForm4_n5_a_label]
}

eventForm4_n5_a_input : Argument {
    parameter = "input"
    form = Binding
    value = eventForm4_n5_a_input_v
}

eventForm4_n5_a_input_v : Binding {
    expression = "input"
    dependencies = ["input"]
}

eventForm4_n5_a_label : Argument {
    parameter = "label"
    form = Binding
    value = eventForm4_n5_a_label_v
}

eventForm4_n5_a_label_v : Binding {
    expression = "input.label"
    dependencies = ["input.label"]
}

eventForm4_n6 : Body {
    form = Call
    call = eventForm4_n6_call
}

eventForm4_n6_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [eventForm4_n6_a_id]
    slots = [eventForm4_n6_children]
}

eventForm4_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fire"
}

eventForm4_n6_children : SlotFill {
    slot = "children"
    content = [eventForm4_n6_text]
}

eventForm4_n6_text : Body {
    form = TextRuns
    runs = eventForm4_n6_runs
}

eventForm4_n6_runs : TextRuns {
    runs = [eventForm4_n6_r0]
}

eventForm4_n6_r0 : Run {
    form = Binding
    binding = eventForm4_n6_r0_v
}

eventForm4_n6_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm4_n7 : Body {
    form = Call
    call = eventForm4_n7_call
}

eventForm4_n7_call : Call {
    component = traceLine4
    arguments = [eventForm4_n7_a_form]
}

eventForm4_n7_a_form : Argument {
    parameter = "form"
    form = Binding
    value = eventForm4_n7_a_form_v
}

eventForm4_n7_a_form_v : Binding {
    expression = "form"
    dependencies = ["form"]
}
