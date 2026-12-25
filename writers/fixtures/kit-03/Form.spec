spec 0.3

package ui::kit;

use ui;

// A form that submits the action its call binds with onSubmit, in the scope its call names with as, or with onChange in place of onSubmit sends it as the person changes an entry, one request at a time and the last change always; its content gives its fields and a SubmitButton and may show the scope's answer, error and note, and the messages of a failed submission name its status, code, reason or detail.
Component kitForm {
    symbol: "Form";
    parameters: [kitForm_p_id, kitForm_p_label, kitForm_p_httpMessage, kitForm_p_httpTextMessage, kitForm_p_httpEmptyMessage, kitForm_p_networkMessage, kitForm_p_answerMessage, kitForm_p_inputMessage, kitForm_p_timeoutMessage, kitForm_p_unknownMessage, kitForm_p_repeatedMessage];
    slots: [kitForm_s_children];
    body: kitForm_n0;
}

Parameter kitForm_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitForm_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitForm_p_httpMessage {
    name: "httpMessage";
    valueType: "Text";
    default: "HTTP {status}: {code}: {error}";
}

Parameter kitForm_p_httpTextMessage {
    name: "httpTextMessage";
    valueType: "Text";
    default: "HTTP {status}: {text}";
}

Parameter kitForm_p_httpEmptyMessage {
    name: "httpEmptyMessage";
    valueType: "Text";
    default: "HTTP {status}";
}

Parameter kitForm_p_networkMessage {
    name: "networkMessage";
    valueType: "Text";
    default: "network: {reason}";
}

Parameter kitForm_p_answerMessage {
    name: "answerMessage";
    valueType: "Text";
    default: "bad answer: {detail}";
}

Parameter kitForm_p_inputMessage {
    name: "inputMessage";
    valueType: "Text";
    default: "bad input: {detail}";
}

Parameter kitForm_p_timeoutMessage {
    name: "timeoutMessage";
    valueType: "Text";
    default: "no answer; the outcome is unknown";
}

Parameter kitForm_p_unknownMessage {
    name: "unknownMessage";
    valueType: "Text";
    default: "It is not known whether the request took effect; check the state before you send it again";
}

Parameter kitForm_p_repeatedMessage {
    name: "repeatedMessage";
    valueType: "Text";
    default: "The request from before was answered";
}

SlotDecl kitForm_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitForm_n0 {
    form: ui::BodyForm.Element;
    element: kitForm_n0_el;
}

Element kitForm_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitForm_n0_id;
    appearance: kitForm_n0_app;
    semantics: kitForm_n0_sem;
    children: [kitForm_n1];
}

Binding kitForm_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitForm_n0_app {
    variant: kitForm_n0_variant;
}

TextRuns kitForm_n0_variant {
    runs: [kitForm_n0_variant_r0];
}

Run kitForm_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-form";
}

Semantics kitForm_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Form;
    label: kitForm_n0_label;
    messages: [kitForm_n0_httpMessage, kitForm_n0_httpTextMessage, kitForm_n0_httpEmptyMessage, kitForm_n0_networkMessage, kitForm_n0_answerMessage, kitForm_n0_inputMessage, kitForm_n0_timeoutMessage, kitForm_n0_unknownMessage, kitForm_n0_repeatedMessage];
}

MessageText kitForm_n0_httpMessage {
    code: "http";
    text: kitForm_n0_httpMessage_text;
}

TextRuns kitForm_n0_httpMessage_text {
    runs: [kitForm_n0_httpMessage_text_r0];
}

Run kitForm_n0_httpMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_httpMessage_text_r0_v;
}

Binding kitForm_n0_httpMessage_text_r0_v {
    expression: "httpMessage";
    dependencies: ["httpMessage"];
}

MessageText kitForm_n0_httpTextMessage {
    code: "httpText";
    text: kitForm_n0_httpTextMessage_text;
}

TextRuns kitForm_n0_httpTextMessage_text {
    runs: [kitForm_n0_httpTextMessage_text_r0];
}

Run kitForm_n0_httpTextMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_httpTextMessage_text_r0_v;
}

Binding kitForm_n0_httpTextMessage_text_r0_v {
    expression: "httpTextMessage";
    dependencies: ["httpTextMessage"];
}

MessageText kitForm_n0_httpEmptyMessage {
    code: "httpEmpty";
    text: kitForm_n0_httpEmptyMessage_text;
}

TextRuns kitForm_n0_httpEmptyMessage_text {
    runs: [kitForm_n0_httpEmptyMessage_text_r0];
}

Run kitForm_n0_httpEmptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_httpEmptyMessage_text_r0_v;
}

Binding kitForm_n0_httpEmptyMessage_text_r0_v {
    expression: "httpEmptyMessage";
    dependencies: ["httpEmptyMessage"];
}

MessageText kitForm_n0_networkMessage {
    code: "network";
    text: kitForm_n0_networkMessage_text;
}

TextRuns kitForm_n0_networkMessage_text {
    runs: [kitForm_n0_networkMessage_text_r0];
}

Run kitForm_n0_networkMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_networkMessage_text_r0_v;
}

Binding kitForm_n0_networkMessage_text_r0_v {
    expression: "networkMessage";
    dependencies: ["networkMessage"];
}

MessageText kitForm_n0_answerMessage {
    code: "answer";
    text: kitForm_n0_answerMessage_text;
}

TextRuns kitForm_n0_answerMessage_text {
    runs: [kitForm_n0_answerMessage_text_r0];
}

Run kitForm_n0_answerMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_answerMessage_text_r0_v;
}

Binding kitForm_n0_answerMessage_text_r0_v {
    expression: "answerMessage";
    dependencies: ["answerMessage"];
}

MessageText kitForm_n0_inputMessage {
    code: "input";
    text: kitForm_n0_inputMessage_text;
}

TextRuns kitForm_n0_inputMessage_text {
    runs: [kitForm_n0_inputMessage_text_r0];
}

Run kitForm_n0_inputMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_inputMessage_text_r0_v;
}

Binding kitForm_n0_inputMessage_text_r0_v {
    expression: "inputMessage";
    dependencies: ["inputMessage"];
}

MessageText kitForm_n0_timeoutMessage {
    code: "timeout";
    text: kitForm_n0_timeoutMessage_text;
}

TextRuns kitForm_n0_timeoutMessage_text {
    runs: [kitForm_n0_timeoutMessage_text_r0];
}

Run kitForm_n0_timeoutMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_timeoutMessage_text_r0_v;
}

Binding kitForm_n0_timeoutMessage_text_r0_v {
    expression: "timeoutMessage";
    dependencies: ["timeoutMessage"];
}

MessageText kitForm_n0_unknownMessage {
    code: "unknown";
    text: kitForm_n0_unknownMessage_text;
}

TextRuns kitForm_n0_unknownMessage_text {
    runs: [kitForm_n0_unknownMessage_text_r0];
}

Run kitForm_n0_unknownMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_unknownMessage_text_r0_v;
}

Binding kitForm_n0_unknownMessage_text_r0_v {
    expression: "unknownMessage";
    dependencies: ["unknownMessage"];
}

MessageText kitForm_n0_repeatedMessage {
    code: "repeated";
    text: kitForm_n0_repeatedMessage_text;
}

TextRuns kitForm_n0_repeatedMessage_text {
    runs: [kitForm_n0_repeatedMessage_text_r0];
}

Run kitForm_n0_repeatedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_repeatedMessage_text_r0_v;
}

Binding kitForm_n0_repeatedMessage_text_r0_v {
    expression: "repeatedMessage";
    dependencies: ["repeatedMessage"];
}

TextRuns kitForm_n0_label {
    runs: [kitForm_n0_label_r0];
}

Run kitForm_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitForm_n0_label_r0_v;
}

Binding kitForm_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitForm_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitForm_n1_slot;
}

SlotRef kitForm_n1_slot {
    name: "children";
}
