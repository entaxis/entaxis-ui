spec 0.1

package ui::console

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, EventBinding, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The form of one event of one instance in a disclosure that its name opens, the refusals the event may answer, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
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
    form = Call
    call = eventForm_n0_call
}

eventForm_n0_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [eventForm_n0_a_id, eventForm_n0_a_label]
    slots = [eventForm_n0_children]
}

eventForm_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

eventForm_n0_a_label : Argument {
    parameter = "label"
    form = Binding
    value = eventForm_n0_a_label_v
}

eventForm_n0_a_label_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n0_children : SlotFill {
    slot = "children"
    content = [eventForm_n1]
}

eventForm_n1 : Body {
    form = Element
    element = eventForm_n1_el
}

eventForm_n1_el : Element {
    id = "form"
    kind = Column
    as = "form"
    appearance = eventForm_n1_app
    semantics = eventForm_n1_sem
    events = [eventForm_n1_submit]
    children = [eventForm_n2, eventForm_n5, eventForm_n7, eventForm_n8]
}

eventForm_n1_app : Appearance {
    variant = eventForm_n1_variant
}

eventForm_n1_variant : TextRuns {
    runs = [eventForm_n1_variant_r0]
}

eventForm_n1_variant_r0 : Run {
    form = Literal
    literal = "kit-form"
}

eventForm_n1_sem : Semantics {
    role = Group
    control = Form
    label = eventForm_n1_label
    messages = [eventForm_n1_httpMessage, eventForm_n1_httpTextMessage, eventForm_n1_httpEmptyMessage, eventForm_n1_networkMessage, eventForm_n1_answerMessage, eventForm_n1_inputMessage, eventForm_n1_timeoutMessage]
}

eventForm_n1_httpMessage : MessageText {
    code = "http"
    text = eventForm_n1_httpMessage_text
}

eventForm_n1_httpMessage_text : TextRuns {
    runs = [eventForm_n1_httpMessage_text_r0]
}

eventForm_n1_httpMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {code}: {error}"
}

eventForm_n1_httpTextMessage : MessageText {
    code = "httpText"
    text = eventForm_n1_httpTextMessage_text
}

eventForm_n1_httpTextMessage_text : TextRuns {
    runs = [eventForm_n1_httpTextMessage_text_r0]
}

eventForm_n1_httpTextMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}: {text}"
}

eventForm_n1_httpEmptyMessage : MessageText {
    code = "httpEmpty"
    text = eventForm_n1_httpEmptyMessage_text
}

eventForm_n1_httpEmptyMessage_text : TextRuns {
    runs = [eventForm_n1_httpEmptyMessage_text_r0]
}

eventForm_n1_httpEmptyMessage_text_r0 : Run {
    form = Literal
    literal = "HTTP {status}"
}

eventForm_n1_networkMessage : MessageText {
    code = "network"
    text = eventForm_n1_networkMessage_text
}

eventForm_n1_networkMessage_text : TextRuns {
    runs = [eventForm_n1_networkMessage_text_r0]
}

eventForm_n1_networkMessage_text_r0 : Run {
    form = Literal
    literal = "network: {reason}"
}

eventForm_n1_answerMessage : MessageText {
    code = "answer"
    text = eventForm_n1_answerMessage_text
}

eventForm_n1_answerMessage_text : TextRuns {
    runs = [eventForm_n1_answerMessage_text_r0]
}

eventForm_n1_answerMessage_text_r0 : Run {
    form = Literal
    literal = "bad answer: {detail}"
}

eventForm_n1_inputMessage : MessageText {
    code = "input"
    text = eventForm_n1_inputMessage_text
}

eventForm_n1_inputMessage_text : TextRuns {
    runs = [eventForm_n1_inputMessage_text_r0]
}

eventForm_n1_inputMessage_text_r0 : Run {
    form = Literal
    literal = "bad input: {detail}"
}

eventForm_n1_timeoutMessage : MessageText {
    code = "timeout"
    text = eventForm_n1_timeoutMessage_text
}

eventForm_n1_timeoutMessage_text : TextRuns {
    runs = [eventForm_n1_timeoutMessage_text_r0]
}

eventForm_n1_timeoutMessage_text_r0 : Run {
    form = Literal
    literal = "no answer; the outcome is unknown"
}

eventForm_n1_label : TextRuns {
    runs = [eventForm_n1_label_r0]
}

eventForm_n1_label_r0 : Run {
    form = Binding
    binding = eventForm_n1_label_r0_v
}

eventForm_n1_label_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n1_submit : EventBinding {
    event = Submit
    action = fireEvent
    arguments = [eventForm_n1_x_collection, eventForm_n1_x_id, eventForm_n1_x_event, eventForm_n1_x_args]
    concurrency = Exclusive
}

eventForm_n1_x_collection : Argument {
    parameter = "collection"
    form = Binding
    value = eventForm_n1_x_collection_v
}

eventForm_n1_x_collection_v : Binding {
    expression = "type.collection"
    dependencies = ["type.collection"]
}

eventForm_n1_x_id : Argument {
    parameter = "id"
    form = Binding
    value = eventForm_n1_x_id_v
}

eventForm_n1_x_id_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

eventForm_n1_x_event : Argument {
    parameter = "event"
    form = Binding
    value = eventForm_n1_x_event_v
}

eventForm_n1_x_event_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n1_x_args : Argument {
    parameter = "args"
    form = Binding
    value = eventForm_n1_x_args_v
}

eventForm_n1_x_args_v : Binding {
    expression = "form.draft"
    dependencies = ["form.draft"]
}

eventForm_n2 : Body {
    form = Call
    call = eventForm_n2_call
}

eventForm_n2_call : Call {
    component = ui::kit::kitTagList
    arguments = [eventForm_n2_a_id, eventForm_n2_a_label]
    slots = [eventForm_n2_children]
}

eventForm_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusals"
}

eventForm_n2_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Refusals"
}

eventForm_n2_children : SlotFill {
    slot = "children"
    content = [eventForm_n3]
}

eventForm_n3 : Body {
    form = Repeat
    repeat = eventForm_n3_repeat
}

eventForm_n3_repeat : Repeat {
    collection = eventForm_n3_of
    item = "refusal"
    key = eventForm_n4_key
    body = eventForm_n4
}

eventForm_n3_of : Binding {
    expression = "event.refusals"
    resultType = "List"
    dependencies = ["event.refusals"]
}

eventForm_n4_key : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n4 : Body {
    form = Call
    call = eventForm_n4_call
}

eventForm_n4_call : Call {
    component = ui::kit::kitBadge
    arguments = [eventForm_n4_a_id]
    slots = [eventForm_n4_children]
}

eventForm_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

eventForm_n4_children : SlotFill {
    slot = "children"
    content = [eventForm_n4_text]
}

eventForm_n4_text : Body {
    form = TextRuns
    runs = eventForm_n4_runs
}

eventForm_n4_runs : TextRuns {
    runs = [eventForm_n4_r0]
}

eventForm_n4_r0 : Run {
    form = Binding
    binding = eventForm_n4_r0_v
}

eventForm_n4_r0_v : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n5 : Body {
    form = Repeat
    repeat = eventForm_n5_repeat
}

eventForm_n5_repeat : Repeat {
    collection = eventForm_n5_of
    item = "input"
    key = eventForm_n6_key
    body = eventForm_n6
}

eventForm_n5_of : Binding {
    expression = "event.inputs"
    resultType = "List"
    dependencies = ["event.inputs"]
}

eventForm_n6_key : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

eventForm_n6 : Body {
    form = Call
    call = eventForm_n6_call
}

eventForm_n6_call : Call {
    component = inputControl
    arguments = [eventForm_n6_a_input, eventForm_n6_a_label]
}

eventForm_n6_a_input : Argument {
    parameter = "input"
    form = Binding
    value = eventForm_n6_a_input_v
}

eventForm_n6_a_input_v : Binding {
    expression = "input"
    dependencies = ["input"]
}

eventForm_n6_a_label : Argument {
    parameter = "label"
    form = Binding
    value = eventForm_n6_a_label_v
}

eventForm_n6_a_label_v : Binding {
    expression = "input.label"
    dependencies = ["input.label"]
}

eventForm_n7 : Body {
    form = Call
    call = eventForm_n7_call
}

eventForm_n7_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [eventForm_n7_a_id]
    slots = [eventForm_n7_children]
}

eventForm_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fire"
}

eventForm_n7_children : SlotFill {
    slot = "children"
    content = [eventForm_n7_text]
}

eventForm_n7_text : Body {
    form = TextRuns
    runs = eventForm_n7_runs
}

eventForm_n7_runs : TextRuns {
    runs = [eventForm_n7_r0]
}

eventForm_n7_r0 : Run {
    form = Binding
    binding = eventForm_n7_r0_v
}

eventForm_n7_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n8 : Body {
    form = Call
    call = eventForm_n8_call
}

eventForm_n8_call : Call {
    component = traceLine
    arguments = [eventForm_n8_a_form]
}

eventForm_n8_a_form : Argument {
    parameter = "form"
    form = Binding
    value = eventForm_n8_a_form_v
}

eventForm_n8_a_form_v : Binding {
    expression = "form"
    dependencies = ["form"]
}
