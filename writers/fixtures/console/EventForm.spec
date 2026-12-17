spec 0.1

package ui::console

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, EventBinding, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The form of one event of one instance, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
eventForm : Component {
    symbol = "EventForm"
    parameters = [eventForm_p_type, eventForm_p_instance, eventForm_p_event]
    body = eventForm_n0
}

eventForm_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

eventForm_p_instance : Parameter {
    name = "instance"
    valueType = "ui::ServiceInstance"
}

eventForm_p_event : Parameter {
    name = "event"
    valueType = "ui::ServiceEvent"
}

eventForm_n0 : Body {
    form = Element
    element = eventForm_n0_el
}

eventForm_n0_el : Element {
    id = "event"
    kind = Column
    as = "form"
    appearance = eventForm_n0_app
    semantics = eventForm_n0_sem
    events = [eventForm_n0_submit]
    children = [eventForm_n1, eventForm_n4, eventForm_n6, eventForm_n7]
}

eventForm_n0_app : Appearance {
    variant = eventForm_n0_variant
}

eventForm_n0_variant : TextRuns {
    runs = [eventForm_n0_variant_r0]
}

eventForm_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

eventForm_n0_sem : Semantics {
    role = Group
    control = Form
    label = eventForm_n0_label
    messages = [eventForm_n0_httpMessage, eventForm_n0_httpTextMessage, eventForm_n0_httpEmptyMessage, eventForm_n0_networkMessage, eventForm_n0_answerMessage, eventForm_n0_inputMessage, eventForm_n0_timeoutMessage]
}

eventForm_n0_httpMessage : MessageText {
    code = "http"
    text = eventForm_n0_httpMessage_text
}

eventForm_n0_httpMessage_text : TextRuns {
    runs = [eventForm_n0_httpMessage_text_r0]
}

eventForm_n0_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

eventForm_n0_httpTextMessage : MessageText {
    code = "httpText"
    text = eventForm_n0_httpTextMessage_text
}

eventForm_n0_httpTextMessage_text : TextRuns {
    runs = [eventForm_n0_httpTextMessage_text_r0]
}

eventForm_n0_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

eventForm_n0_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = eventForm_n0_httpEmptyMessage_text
}

eventForm_n0_httpEmptyMessage_text : TextRuns {
    runs = [eventForm_n0_httpEmptyMessage_text_r0]
}

eventForm_n0_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

eventForm_n0_networkMessage : MessageText {
    code = "network"
    text = eventForm_n0_networkMessage_text
}

eventForm_n0_networkMessage_text : TextRuns {
    runs = [eventForm_n0_networkMessage_text_r0]
}

eventForm_n0_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

eventForm_n0_answerMessage : MessageText {
    code = "answer"
    text = eventForm_n0_answerMessage_text
}

eventForm_n0_answerMessage_text : TextRuns {
    runs = [eventForm_n0_answerMessage_text_r0]
}

eventForm_n0_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

eventForm_n0_inputMessage : MessageText {
    code = "input"
    text = eventForm_n0_inputMessage_text
}

eventForm_n0_inputMessage_text : TextRuns {
    runs = [eventForm_n0_inputMessage_text_r0]
}

eventForm_n0_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

eventForm_n0_timeoutMessage : MessageText {
    code = "timeout"
    text = eventForm_n0_timeoutMessage_text
}

eventForm_n0_timeoutMessage_text : TextRuns {
    runs = [eventForm_n0_timeoutMessage_text_r0]
}

eventForm_n0_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "no answer; the outcome is unknown"
}

eventForm_n0_label : TextRuns {
    runs = [eventForm_n0_label_r0]
}

eventForm_n0_label_r0 : Run {
    form = Binding
    binding = eventForm_n0_label_r0_v
}

eventForm_n0_label_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n0_submit : EventBinding {
    event = Submit
    action = fireEvent
    arguments = [eventForm_n0_x_collection, eventForm_n0_x_id, eventForm_n0_x_event, eventForm_n0_x_args]
    concurrency = Exclusive
}

eventForm_n0_x_collection : Argument {
    parameter = "collection"
    form = Binding
    value = eventForm_n0_x_collection_v
}

eventForm_n0_x_collection_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

eventForm_n0_x_id : Argument {
    parameter = "id"
    form = Binding
    value = eventForm_n0_x_id_v
}

eventForm_n0_x_id_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

eventForm_n0_x_event : Argument {
    parameter = "event"
    form = Binding
    value = eventForm_n0_x_event_v
}

eventForm_n0_x_event_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n0_x_args : Argument {
    parameter = "args"
    form = Binding
    value = eventForm_n0_x_args_v
}

eventForm_n0_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

eventForm_n1 : Body {
    form = Call
    call = eventForm_n1_call
}

eventForm_n1_call : Call {
    component = ui::kit::kitCollection
    arguments = [eventForm_n1_a_id, eventForm_n1_a_label]
    slots = [eventForm_n1_children]
}

eventForm_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusals"
}

eventForm_n1_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Refusals"
}

eventForm_n1_children : SlotFill {
    slot = "children"
    content = [eventForm_n2]
}

eventForm_n2 : Body {
    form = Repeat
    repeat = eventForm_n2_repeat
}

eventForm_n2_repeat : Repeat {
    collection = eventForm_n2_of
    item = "refusal"
    key = eventForm_n3_key
    body = eventForm_n3
}

eventForm_n2_of : Binding {
    expression = "event.refusals"
    resultType = "List"
    dependencies = ["event.refusals"]
}

eventForm_n3_key : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n3 : Body {
    form = Call
    call = eventForm_n3_call
}

eventForm_n3_call : Call {
    component = ui::kit::kitBadge
    arguments = [eventForm_n3_a_id]
    slots = [eventForm_n3_children]
}

eventForm_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

eventForm_n3_children : SlotFill {
    slot = "children"
    content = [eventForm_n3_text]
}

eventForm_n3_text : Body {
    form = TextRuns
    runs = eventForm_n3_runs
}

eventForm_n3_runs : TextRuns {
    runs = [eventForm_n3_r0]
}

eventForm_n3_r0 : Run {
    form = Binding
    binding = eventForm_n3_r0_v
}

eventForm_n3_r0_v : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n4 : Body {
    form = Repeat
    repeat = eventForm_n4_repeat
}

eventForm_n4_repeat : Repeat {
    collection = eventForm_n4_of
    item = "input"
    key = eventForm_n5_key
    body = eventForm_n5
}

eventForm_n4_of : Binding {
    expression = "event.inputs"
    resultType = "List"
    dependencies = ["event.inputs"]
}

eventForm_n5_key : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

eventForm_n5 : Body {
    form = Call
    call = eventForm_n5_call
}

eventForm_n5_call : Call {
    component = inputControl
    arguments = [eventForm_n5_a_input, eventForm_n5_a_label]
}

eventForm_n5_a_input : Argument {
    parameter = "input"
    form = Binding
    value = eventForm_n5_a_input_v
}

eventForm_n5_a_input_v : Binding {
    expression = "input"
    dependencies = ["input"]
}

eventForm_n5_a_label : Argument {
    parameter = "label"
    form = Binding
    value = eventForm_n5_a_label_v
}

eventForm_n5_a_label_v : Binding {
    expression = "input.label"
    dependencies = ["input.label"]
}

eventForm_n6 : Body {
    form = Call
    call = eventForm_n6_call
}

eventForm_n6_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [eventForm_n6_a_id]
    slots = [eventForm_n6_children]
}

eventForm_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fire"
}

eventForm_n6_children : SlotFill {
    slot = "children"
    content = [eventForm_n6_text]
}

eventForm_n6_text : Body {
    form = TextRuns
    runs = eventForm_n6_runs
}

eventForm_n6_runs : TextRuns {
    runs = [eventForm_n6_r0]
}

eventForm_n6_r0 : Run {
    form = Binding
    binding = eventForm_n6_r0_v
}

eventForm_n6_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n7 : Body {
    form = Call
    call = eventForm_n7_call
}

eventForm_n7_call : Call {
    component = traceLine
    arguments = [eventForm_n7_a_form]
}

eventForm_n7_a_form : Argument {
    parameter = "form"
    form = Binding
    value = eventForm_n7_a_form_v
}

eventForm_n7_a_form_v : Binding {
    expression = "form"
    dependencies = ["form"]
}
