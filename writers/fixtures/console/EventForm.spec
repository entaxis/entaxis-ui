spec 0.1

package ui::console

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, EventBinding, MessageText, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The form of one event of one instance in a disclosure that its name opens, whether the instance's state has a transition on the event, the refusals the event may answer, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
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
    children = [eventForm_n2, eventForm_n10, eventForm_n13, eventForm_n15, eventForm_n16]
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
    form = Choose
    choose = eventForm_n2_choose
}

eventForm_n2_choose : Choose {
    predicate = eventForm_n2_test
    thenBody = eventForm_n3
    elseBody = eventForm_n9
}

eventForm_n2_test : Binding {
    expression = "type.stateField != \"\""
    resultType = "Bool"
    dependencies = ["type.stateField"]
}

eventForm_n3 : Body {
    form = Call
    call = eventForm_n3_call
}

eventForm_n3_call : Call {
    component = ui::kit::kitInline
    arguments = [eventForm_n3_a_id]
    slots = [eventForm_n3_children]
}

eventForm_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "availability"
}

eventForm_n3_children : SlotFill {
    slot = "children"
    content = [eventForm_n4, eventForm_n8]
}

eventForm_n4 : Body {
    form = Repeat
    repeat = eventForm_n4_repeat
}

eventForm_n4_repeat : Repeat {
    collection = eventForm_n4_of
    item = "from"
    key = eventForm_n5_key
    body = eventForm_n5
}

eventForm_n4_of : Binding {
    expression = "event.from"
    resultType = "List"
    dependencies = ["event.from"]
}

eventForm_n5_key : Binding {
    expression = "from"
    dependencies = ["from"]
}

eventForm_n5 : Body {
    form = Call
    call = eventForm_n5_call
}

eventForm_n5_call : Call {
    component = ui::kit::kitInline
    arguments = [eventForm_n5_a_id]
    slots = [eventForm_n5_children]
}

eventForm_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

eventForm_n5_children : SlotFill {
    slot = "children"
    content = [eventForm_n6]
}

eventForm_n6 : Body {
    form = Choose
    choose = eventForm_n6_choose
}

eventForm_n6_choose : Choose {
    predicate = eventForm_n6_test
    thenBody = eventForm_n7
}

eventForm_n6_test : Binding {
    expression = "from == instance.state"
    resultType = "Bool"
    dependencies = ["from", "instance.state"]
}

eventForm_n7 : Body {
    form = Call
    call = eventForm_n7_call
}

eventForm_n7_call : Call {
    component = ui::kit::kitAvailable
    arguments = [eventForm_n7_a_id]
    slots = [eventForm_n7_children]
}

eventForm_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "from"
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
    runs = [eventForm_n7_r0, eventForm_n7_r1]
}

eventForm_n7_r0 : Run {
    form = Literal
    literal = "Available in "
}

eventForm_n7_r1 : Run {
    form = Binding
    binding = eventForm_n7_r1_v
}

eventForm_n7_r1_v : Binding {
    expression = "from"
    dependencies = ["from"]
}

eventForm_n8 : Body {
    form = Call
    call = eventForm_n8_call
}

eventForm_n8_call : Call {
    component = ui::kit::kitUnavailable
    arguments = [eventForm_n8_a_id]
    slots = [eventForm_n8_children]
}

eventForm_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "blocked"
}

eventForm_n8_children : SlotFill {
    slot = "children"
    content = [eventForm_n8_text]
}

eventForm_n8_text : Body {
    form = TextRuns
    runs = eventForm_n8_runs
}

eventForm_n8_runs : TextRuns {
    runs = [eventForm_n8_r0, eventForm_n8_r1, eventForm_n8_r2, eventForm_n8_r3]
}

eventForm_n8_r0 : Run {
    form = Literal
    literal = "No transition on "
}

eventForm_n8_r1 : Run {
    form = Binding
    binding = eventForm_n8_r1_v
}

eventForm_n8_r1_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n8_r2 : Run {
    form = Literal
    literal = " from "
}

eventForm_n8_r3 : Run {
    form = Binding
    binding = eventForm_n8_r3_v
}

eventForm_n8_r3_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}

eventForm_n9 : Body {
    form = Call
    call = eventForm_n9_call
}

eventForm_n9_call : Call {
    component = ui::kit::kitAvailable
    arguments = [eventForm_n9_a_id]
    slots = [eventForm_n9_children]
}

eventForm_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "always"
}

eventForm_n9_children : SlotFill {
    slot = "children"
    content = [eventForm_n9_text]
}

eventForm_n9_text : Body {
    form = TextRuns
    runs = eventForm_n9_runs
}

eventForm_n9_runs : TextRuns {
    runs = [eventForm_n9_r0]
}

eventForm_n9_r0 : Run {
    form = Literal
    literal = "Available in every state"
}

eventForm_n10 : Body {
    form = Call
    call = eventForm_n10_call
}

eventForm_n10_call : Call {
    component = ui::kit::kitChipRow
    arguments = [eventForm_n10_a_id, eventForm_n10_a_label]
    slots = [eventForm_n10_children]
}

eventForm_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusals"
}

eventForm_n10_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Refusals"
}

eventForm_n10_children : SlotFill {
    slot = "children"
    content = [eventForm_n11]
}

eventForm_n11 : Body {
    form = Repeat
    repeat = eventForm_n11_repeat
}

eventForm_n11_repeat : Repeat {
    collection = eventForm_n11_of
    item = "refusal"
    key = eventForm_n12_key
    body = eventForm_n12
}

eventForm_n11_of : Binding {
    expression = "event.refusals"
    resultType = "List"
    dependencies = ["event.refusals"]
}

eventForm_n12_key : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n12 : Body {
    form = Call
    call = eventForm_n12_call
}

eventForm_n12_call : Call {
    component = ui::kit::kitBadge
    arguments = [eventForm_n12_a_id]
    slots = [eventForm_n12_children]
}

eventForm_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

eventForm_n12_children : SlotFill {
    slot = "children"
    content = [eventForm_n12_text]
}

eventForm_n12_text : Body {
    form = TextRuns
    runs = eventForm_n12_runs
}

eventForm_n12_runs : TextRuns {
    runs = [eventForm_n12_r0]
}

eventForm_n12_r0 : Run {
    form = Binding
    binding = eventForm_n12_r0_v
}

eventForm_n12_r0_v : Binding {
    expression = "refusal"
    dependencies = ["refusal"]
}

eventForm_n13 : Body {
    form = Repeat
    repeat = eventForm_n13_repeat
}

eventForm_n13_repeat : Repeat {
    collection = eventForm_n13_of
    item = "input"
    key = eventForm_n14_key
    body = eventForm_n14
}

eventForm_n13_of : Binding {
    expression = "event.inputs"
    resultType = "List"
    dependencies = ["event.inputs"]
}

eventForm_n14_key : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

eventForm_n14 : Body {
    form = Call
    call = eventForm_n14_call
}

eventForm_n14_call : Call {
    component = inputControl
    arguments = [eventForm_n14_a_input, eventForm_n14_a_label]
}

eventForm_n14_a_input : Argument {
    parameter = "input"
    form = Binding
    value = eventForm_n14_a_input_v
}

eventForm_n14_a_input_v : Binding {
    expression = "input"
    dependencies = ["input"]
}

eventForm_n14_a_label : Argument {
    parameter = "label"
    form = Binding
    value = eventForm_n14_a_label_v
}

eventForm_n14_a_label_v : Binding {
    expression = "input.label"
    dependencies = ["input.label"]
}

eventForm_n15 : Body {
    form = Call
    call = eventForm_n15_call
}

eventForm_n15_call : Call {
    component = ui::kit::kitSubmitButton
    arguments = [eventForm_n15_a_id]
    slots = [eventForm_n15_children]
}

eventForm_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fire"
}

eventForm_n15_children : SlotFill {
    slot = "children"
    content = [eventForm_n15_text]
}

eventForm_n15_text : Body {
    form = TextRuns
    runs = eventForm_n15_runs
}

eventForm_n15_runs : TextRuns {
    runs = [eventForm_n15_r0]
}

eventForm_n15_r0 : Run {
    form = Binding
    binding = eventForm_n15_r0_v
}

eventForm_n15_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

eventForm_n16 : Body {
    form = Call
    call = eventForm_n16_call
}

eventForm_n16_call : Call {
    component = traceLine
    arguments = [eventForm_n16_a_form]
}

eventForm_n16_a_form : Argument {
    parameter = "form"
    form = Binding
    value = eventForm_n16_a_form_v
}

eventForm_n16_a_form_v : Binding {
    expression = "form"
    dependencies = ["form"]
}
