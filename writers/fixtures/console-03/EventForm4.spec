spec 0.3

package ui::console;

use ui;

// The form of one operation of one instance on spec-service/4, every input as a typed control sent as a value of spec-model/2, then the answer, a trace line of spec-model/2; the messages of a failed submission name its status, code, reason or detail.
Component eventForm4 {
    symbol: "EventForm4";
    parameters: [eventForm4_p_type, eventForm4_p_instance, eventForm4_p_event];
    body: eventForm4_n0;
}

Parameter eventForm4_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Parameter eventForm4_p_instance {
    name: "instance";
    valueType: "ui::ServiceInstance4";
}

Parameter eventForm4_p_event {
    name: "event";
    valueType: "ui::ServiceEvent";
}

Body eventForm4_n0 {
    form: ui::BodyForm.Element;
    element: eventForm4_n0_el;
}

Element eventForm4_n0_el {
    id: "event";
    kind: ui::ElementKind.Column;
    as: "form";
    appearance: eventForm4_n0_app;
    semantics: eventForm4_n0_sem;
    events: [eventForm4_n0_submit];
    children: [eventForm4_n1, eventForm4_n4, eventForm4_n6, eventForm4_n7];
}

Appearance eventForm4_n0_app {
    variant: eventForm4_n0_variant;
}

TextRuns eventForm4_n0_variant {
    runs: [eventForm4_n0_variant_r0];
}

Run eventForm4_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-form";
}

Semantics eventForm4_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Form;
    label: eventForm4_n0_label;
    messages: [eventForm4_n0_httpMessage, eventForm4_n0_httpTextMessage, eventForm4_n0_httpEmptyMessage, eventForm4_n0_networkMessage, eventForm4_n0_answerMessage, eventForm4_n0_inputMessage, eventForm4_n0_timeoutMessage, eventForm4_n0_unknownMessage, eventForm4_n0_repeatedMessage];
}

MessageText eventForm4_n0_httpMessage {
    code: "http";
    text: eventForm4_n0_httpMessage_text;
}

TextRuns eventForm4_n0_httpMessage_text {
    runs: [eventForm4_n0_httpMessage_text_r0];
}

Run eventForm4_n0_httpMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {code}: {error}";
}

MessageText eventForm4_n0_httpTextMessage {
    code: "httpText";
    text: eventForm4_n0_httpTextMessage_text;
}

TextRuns eventForm4_n0_httpTextMessage_text {
    runs: [eventForm4_n0_httpTextMessage_text_r0];
}

Run eventForm4_n0_httpTextMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {text}";
}

MessageText eventForm4_n0_httpEmptyMessage {
    code: "httpEmpty";
    text: eventForm4_n0_httpEmptyMessage_text;
}

TextRuns eventForm4_n0_httpEmptyMessage_text {
    runs: [eventForm4_n0_httpEmptyMessage_text_r0];
}

Run eventForm4_n0_httpEmptyMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}";
}

MessageText eventForm4_n0_networkMessage {
    code: "network";
    text: eventForm4_n0_networkMessage_text;
}

TextRuns eventForm4_n0_networkMessage_text {
    runs: [eventForm4_n0_networkMessage_text_r0];
}

Run eventForm4_n0_networkMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "network: {reason}";
}

MessageText eventForm4_n0_answerMessage {
    code: "answer";
    text: eventForm4_n0_answerMessage_text;
}

TextRuns eventForm4_n0_answerMessage_text {
    runs: [eventForm4_n0_answerMessage_text_r0];
}

Run eventForm4_n0_answerMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad answer: {detail}";
}

MessageText eventForm4_n0_inputMessage {
    code: "input";
    text: eventForm4_n0_inputMessage_text;
}

TextRuns eventForm4_n0_inputMessage_text {
    runs: [eventForm4_n0_inputMessage_text_r0];
}

Run eventForm4_n0_inputMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad input: {detail}";
}

MessageText eventForm4_n0_timeoutMessage {
    code: "timeout";
    text: eventForm4_n0_timeoutMessage_text;
}

TextRuns eventForm4_n0_timeoutMessage_text {
    runs: [eventForm4_n0_timeoutMessage_text_r0];
}

Run eventForm4_n0_timeoutMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "no answer; the outcome is unknown";
}

MessageText eventForm4_n0_unknownMessage {
    code: "unknown";
    text: eventForm4_n0_unknownMessage_text;
}

TextRuns eventForm4_n0_unknownMessage_text {
    runs: [eventForm4_n0_unknownMessage_text_r0];
}

Run eventForm4_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "It is not known whether the request took effect; check the state before you send it again";
}

MessageText eventForm4_n0_repeatedMessage {
    code: "repeated";
    text: eventForm4_n0_repeatedMessage_text;
}

TextRuns eventForm4_n0_repeatedMessage_text {
    runs: [eventForm4_n0_repeatedMessage_text_r0];
}

Run eventForm4_n0_repeatedMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "The request from before was answered";
}

TextRuns eventForm4_n0_label {
    runs: [eventForm4_n0_label_r0];
}

Run eventForm4_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: eventForm4_n0_label_r0_v;
}

Binding eventForm4_n0_label_r0_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

EventBinding eventForm4_n0_submit {
    event: ui::UiEvent.Submit;
    action: fireEvent4;
    arguments: [eventForm4_n0_x_path, eventForm4_n0_x_id, eventForm4_n0_x_event, eventForm4_n0_x_args];
    concurrency: ui::Concurrency.Exclusive;
}

Argument eventForm4_n0_x_path {
    parameter: "path";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n0_x_path_v;
}

Binding eventForm4_n0_x_path_v {
    expression: "event.firePath";
    dependencies: ["event.firePath"];
}

Argument eventForm4_n0_x_id {
    parameter: "id";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n0_x_id_v;
}

Binding eventForm4_n0_x_id_v {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Argument eventForm4_n0_x_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n0_x_event_v;
}

Binding eventForm4_n0_x_event_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Argument eventForm4_n0_x_args {
    parameter: "args";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n0_x_args_v;
}

Binding eventForm4_n0_x_args_v {
    expression: "form.draft";
    dependencies: ["form.draft"];
}

Body eventForm4_n1 {
    form: ui::BodyForm.Call;
    call: eventForm4_n1_call;
}

Call eventForm4_n1_call {
    component: ui::kit::kitCollection;
    arguments: [eventForm4_n1_a_id, eventForm4_n1_a_label];
    slots: [eventForm4_n1_children];
}

Argument eventForm4_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusals";
}

Argument eventForm4_n1_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Refusals";
}

SlotFill eventForm4_n1_children {
    slot: "children";
    content: [eventForm4_n2];
}

Body eventForm4_n2 {
    form: ui::BodyForm.Repeat;
    repeat: eventForm4_n2_repeat;
}

Repeat eventForm4_n2_repeat {
    collection: eventForm4_n2_of;
    item: "refusal";
    key: eventForm_four_key_d;
    body: eventForm4_n3;
}

Binding eventForm4_n2_of {
    expression: "event.refusals";
    resultType: "List";
    dependencies: ["event.refusals"];
}

Binding eventForm_four_key_d {
    expression: "refusal";
    dependencies: ["refusal"];
}

Body eventForm4_n3 {
    form: ui::BodyForm.Call;
    call: eventForm4_n3_call;
}

Call eventForm4_n3_call {
    component: ui::kit::kitBadge;
    arguments: [eventForm4_n3_a_id];
    slots: [eventForm4_n3_children];
}

Argument eventForm4_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill eventForm4_n3_children {
    slot: "children";
    content: [eventForm4_n3_text];
}

Body eventForm4_n3_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm4_n3_runs;
}

TextRuns eventForm4_n3_runs {
    runs: [eventForm4_n3_r0];
}

Run eventForm4_n3_r0 {
    form: ui::RunForm.Binding;
    binding: eventForm4_n3_r0_v;
}

Binding eventForm4_n3_r0_v {
    expression: "refusal";
    dependencies: ["refusal"];
}

Body eventForm4_n4 {
    form: ui::BodyForm.Repeat;
    repeat: eventForm4_n4_repeat;
}

Repeat eventForm4_n4_repeat {
    collection: eventForm4_n4_of;
    item: "input";
    key: eventForm_four_key_f;
    body: eventForm4_n5;
}

Binding eventForm4_n4_of {
    expression: "event.inputs";
    resultType: "List";
    dependencies: ["event.inputs"];
}

Binding eventForm_four_key_f {
    expression: "input.name";
    dependencies: ["input.name"];
}

Body eventForm4_n5 {
    form: ui::BodyForm.Call;
    call: eventForm4_n5_call;
}

Call eventForm4_n5_call {
    component: inputControl;
    arguments: [eventForm4_n5_a_input, eventForm4_n5_a_label];
}

Argument eventForm4_n5_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n5_a_input_v;
}

Binding eventForm4_n5_a_input_v {
    expression: "input";
    dependencies: ["input"];
}

Argument eventForm4_n5_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n5_a_label_v;
}

Binding eventForm4_n5_a_label_v {
    expression: "input.label";
    dependencies: ["input.label"];
}

Body eventForm4_n6 {
    form: ui::BodyForm.Call;
    call: eventForm4_n6_call;
}

Call eventForm4_n6_call {
    component: ui::kit::kitSubmitButton;
    arguments: [eventForm4_n6_a_id];
    slots: [eventForm4_n6_children];
}

Argument eventForm4_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "fire";
}

SlotFill eventForm4_n6_children {
    slot: "children";
    content: [eventForm4_n6_text];
}

Body eventForm4_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm4_n6_runs;
}

TextRuns eventForm4_n6_runs {
    runs: [eventForm4_n6_r0];
}

Run eventForm4_n6_r0 {
    form: ui::RunForm.Binding;
    binding: eventForm4_n6_r0_v;
}

Binding eventForm4_n6_r0_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body eventForm4_n7 {
    form: ui::BodyForm.Call;
    call: eventForm4_n7_call;
}

Call eventForm4_n7_call {
    component: traceLine4;
    arguments: [eventForm4_n7_a_form];
}

Argument eventForm4_n7_a_form {
    parameter: "form";
    form: ui::ArgumentForm.Binding;
    value: eventForm4_n7_a_form_v;
}

Binding eventForm4_n7_a_form_v {
    expression: "form";
    dependencies: ["form"];
}
