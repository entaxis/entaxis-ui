spec 0.3

package ui::console;

use ui;

// The form of one event of one instance in a disclosure that its name opens, named for a screen reader by the message disclosureName with the event's and the instance's names, whether the instance's state has a transition on the event, while an event of a type without a machine is available with no note, the refusals the event may answer, every input as a typed control, then the answer, in the kit's Form, whose messages of a failed submission name its status, code, reason or detail.
Component eventForm {
    symbol: "EventForm";
    parameters: [eventForm_p_type, eventForm_p_instance, eventForm_p_event, eventForm_p_disclosureName];
    body: eventForm_n0;
}

Parameter eventForm_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Parameter eventForm_p_instance {
    name: "instance";
    valueType: "ui::ServiceInstance";
}

Parameter eventForm_p_event {
    name: "event";
    valueType: "ui::ServiceEvent";
}

Parameter eventForm_p_disclosureName {
    name: "disclosureName";
    valueType: "Text";
    default: "{event} {instance}";
}

Body eventForm_n0 {
    form: ui::BodyForm.Call;
    call: eventForm_n0_call;
}

Call eventForm_n0_call {
    component: ui::kit::kitDisclosure;
    arguments: [eventForm_n0_a_id, eventForm_n0_a_label, eventForm_n0_a_accessibleName, eventForm_n0_a_available];
    slots: [eventForm_n0_children];
}

Argument eventForm_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "event";
}

Argument eventForm_n0_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n0_a_label_v;
}

Binding eventForm_n0_a_label_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Argument eventForm_n0_a_accessibleName {
    parameter: "accessibleName";
    form: ui::ArgumentForm.Message;
    message: eventForm_n0_a_accessibleName_message;
}

Message eventForm_n0_a_accessibleName_message {
    key: "disclosureName";
    arguments: [eventForm_n0_a_accessibleName_message_event, eventForm_n0_a_accessibleName_message_instance];
}

Argument eventForm_n0_a_accessibleName_message_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n0_a_accessibleName_message_event_v;
}

Binding eventForm_n0_a_accessibleName_message_event_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Argument eventForm_n0_a_accessibleName_message_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n0_a_accessibleName_message_instance_v;
}

Binding eventForm_n0_a_accessibleName_message_instance_v {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Argument eventForm_n0_a_available {
    parameter: "available";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n0_a_available_v;
}

Binding eventForm_n0_a_available_v {
    expression: "count(type.states) == 0";
    dependencies: ["type.states"];
}

SlotFill eventForm_n0_children {
    slot: "children";
    content: [eventForm_n1];
}

Body eventForm_n1 {
    form: ui::BodyForm.Call;
    call: eventForm_n1_call;
}

Call eventForm_n1_call {
    component: ui::kit::kitForm;
    arguments: [eventForm_n1_a_id, eventForm_n1_a_label];
    slots: [eventForm_n1_children];
    as: "form";
    events: [eventForm_n1_submit];
}

Argument eventForm_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "form";
}

Argument eventForm_n1_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n1_a_label_v;
}

Binding eventForm_n1_a_label_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

EventBinding eventForm_n1_submit {
    event: ui::UiEvent.Submit;
    action: fireEvent;
    arguments: [eventForm_n1_x_path, eventForm_n1_x_id, eventForm_n1_x_event, eventForm_n1_x_args];
    concurrency: ui::Concurrency.Exclusive;
}

Argument eventForm_n1_x_path {
    parameter: "path";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n1_x_path_v;
}

Binding eventForm_n1_x_path_v {
    expression: "event.firePath";
    dependencies: ["event.firePath"];
}

Argument eventForm_n1_x_id {
    parameter: "id";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n1_x_id_v;
}

Binding eventForm_n1_x_id_v {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Argument eventForm_n1_x_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n1_x_event_v;
}

Binding eventForm_n1_x_event_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Argument eventForm_n1_x_args {
    parameter: "args";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n1_x_args_v;
}

Binding eventForm_n1_x_args_v {
    expression: "form.draft";
    dependencies: ["form.draft"];
}

SlotFill eventForm_n1_children {
    slot: "children";
    content: [eventForm_n2, eventForm_n9, eventForm_n12, eventForm_n14, eventForm_n15];
}

Body eventForm_n2 {
    form: ui::BodyForm.Choose;
    choose: eventForm_n2_choose;
}

Choose eventForm_n2_choose {
    predicate: eventForm_n2_test;
    thenBody: eventForm_n3;
}

Binding eventForm_n2_test {
    expression: "type.stateField != \"\"";
    resultType: "Bool";
    dependencies: ["type.stateField"];
}

Body eventForm_n3 {
    form: ui::BodyForm.Call;
    call: eventForm_n3_call;
}

Call eventForm_n3_call {
    component: ui::kit::kitInline;
    arguments: [eventForm_n3_a_id];
    slots: [eventForm_n3_children];
}

Argument eventForm_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "availability";
}

SlotFill eventForm_n3_children {
    slot: "children";
    content: [eventForm_n4, eventForm_n8];
}

Body eventForm_n4 {
    form: ui::BodyForm.Repeat;
    repeat: eventForm_n4_repeat;
}

Repeat eventForm_n4_repeat {
    collection: eventForm_n4_of;
    item: "from";
    key: eventForm_n5_key;
    body: eventForm_n5;
}

Binding eventForm_n4_of {
    expression: "event.from";
    resultType: "List";
    dependencies: ["event.from"];
}

Binding eventForm_n5_key {
    expression: "from";
    dependencies: ["from"];
}

Body eventForm_n5 {
    form: ui::BodyForm.Call;
    call: eventForm_n5_call;
}

Call eventForm_n5_call {
    component: ui::kit::kitInline;
    arguments: [eventForm_n5_a_id];
    slots: [eventForm_n5_children];
}

Argument eventForm_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state";
}

SlotFill eventForm_n5_children {
    slot: "children";
    content: [eventForm_n6];
}

Body eventForm_n6 {
    form: ui::BodyForm.Choose;
    choose: eventForm_n6_choose;
}

Choose eventForm_n6_choose {
    predicate: eventForm_n6_test;
    thenBody: eventForm_n7;
}

Binding eventForm_n6_test {
    expression: "from == instance.state";
    resultType: "Bool";
    dependencies: ["from", "instance.state"];
}

Body eventForm_n7 {
    form: ui::BodyForm.Call;
    call: eventForm_n7_call;
}

Call eventForm_n7_call {
    component: ui::kit::kitAvailable;
    arguments: [eventForm_n7_a_id];
    slots: [eventForm_n7_children];
}

Argument eventForm_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "from";
}

SlotFill eventForm_n7_children {
    slot: "children";
    content: [eventForm_n7_text];
}

Body eventForm_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm_n7_runs;
}

TextRuns eventForm_n7_runs {
    runs: [eventForm_n7_r0, eventForm_n7_r1];
}

Run eventForm_n7_r0 {
    form: ui::RunForm.Literal;
    literal: "Available in ";
}

Run eventForm_n7_r1 {
    form: ui::RunForm.Binding;
    binding: eventForm_n7_r1_v;
}

Binding eventForm_n7_r1_v {
    expression: "from";
    dependencies: ["from"];
}

Body eventForm_n8 {
    form: ui::BodyForm.Call;
    call: eventForm_n8_call;
}

Call eventForm_n8_call {
    component: ui::kit::kitUnavailable;
    arguments: [eventForm_n8_a_id];
    slots: [eventForm_n8_children];
}

Argument eventForm_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "blocked";
}

SlotFill eventForm_n8_children {
    slot: "children";
    content: [eventForm_n8_text];
}

Body eventForm_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm_n8_runs;
}

TextRuns eventForm_n8_runs {
    runs: [eventForm_n8_r0, eventForm_n8_r1, eventForm_n8_r2, eventForm_n8_r3];
}

Run eventForm_n8_r0 {
    form: ui::RunForm.Literal;
    literal: "No transition on ";
}

Run eventForm_n8_r1 {
    form: ui::RunForm.Binding;
    binding: eventForm_n8_r1_v;
}

Binding eventForm_n8_r1_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Run eventForm_n8_r2 {
    form: ui::RunForm.Literal;
    literal: " from ";
}

Run eventForm_n8_r3 {
    form: ui::RunForm.Binding;
    binding: eventForm_n8_r3_v;
}

Binding eventForm_n8_r3_v {
    expression: "instance.state";
    dependencies: ["instance.state"];
}

Body eventForm_n9 {
    form: ui::BodyForm.Call;
    call: eventForm_n9_call;
}

Call eventForm_n9_call {
    component: ui::kit::kitChipRow;
    arguments: [eventForm_n9_a_id, eventForm_n9_a_label];
    slots: [eventForm_n9_children];
}

Argument eventForm_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusals";
}

Argument eventForm_n9_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Refusals";
}

SlotFill eventForm_n9_children {
    slot: "children";
    content: [eventForm_n10];
}

Body eventForm_n10 {
    form: ui::BodyForm.Repeat;
    repeat: eventForm_n10_repeat;
}

Repeat eventForm_n10_repeat {
    collection: eventForm_n10_of;
    item: "refusal";
    key: eventForm_n11_key;
    body: eventForm_n11;
}

Binding eventForm_n10_of {
    expression: "event.refusals";
    resultType: "List";
    dependencies: ["event.refusals"];
}

Binding eventForm_n11_key {
    expression: "refusal";
    dependencies: ["refusal"];
}

Body eventForm_n11 {
    form: ui::BodyForm.Call;
    call: eventForm_n11_call;
}

Call eventForm_n11_call {
    component: ui::kit::kitBadge;
    arguments: [eventForm_n11_a_id];
    slots: [eventForm_n11_children];
}

Argument eventForm_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill eventForm_n11_children {
    slot: "children";
    content: [eventForm_n11_text];
}

Body eventForm_n11_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm_n11_runs;
}

TextRuns eventForm_n11_runs {
    runs: [eventForm_n11_r0];
}

Run eventForm_n11_r0 {
    form: ui::RunForm.Binding;
    binding: eventForm_n11_r0_v;
}

Binding eventForm_n11_r0_v {
    expression: "refusal";
    dependencies: ["refusal"];
}

Body eventForm_n12 {
    form: ui::BodyForm.Repeat;
    repeat: eventForm_n12_repeat;
}

Repeat eventForm_n12_repeat {
    collection: eventForm_n12_of;
    item: "input";
    key: eventForm_n13_key;
    body: eventForm_n13;
}

Binding eventForm_n12_of {
    expression: "event.inputs";
    resultType: "List";
    dependencies: ["event.inputs"];
}

Binding eventForm_n13_key {
    expression: "input.name";
    dependencies: ["input.name"];
}

Body eventForm_n13 {
    form: ui::BodyForm.Call;
    call: eventForm_n13_call;
}

Call eventForm_n13_call {
    component: inputControl;
    arguments: [eventForm_n13_a_input, eventForm_n13_a_label];
}

Argument eventForm_n13_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n13_a_input_v;
}

Binding eventForm_n13_a_input_v {
    expression: "input";
    dependencies: ["input"];
}

Argument eventForm_n13_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n13_a_label_v;
}

Binding eventForm_n13_a_label_v {
    expression: "input.label";
    dependencies: ["input.label"];
}

Body eventForm_n14 {
    form: ui::BodyForm.Call;
    call: eventForm_n14_call;
}

Call eventForm_n14_call {
    component: ui::kit::kitSubmitButton;
    arguments: [eventForm_n14_a_id];
    slots: [eventForm_n14_children];
}

Argument eventForm_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "fire";
}

SlotFill eventForm_n14_children {
    slot: "children";
    content: [eventForm_n14_text];
}

Body eventForm_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: eventForm_n14_runs;
}

TextRuns eventForm_n14_runs {
    runs: [eventForm_n14_r0];
}

Run eventForm_n14_r0 {
    form: ui::RunForm.Binding;
    binding: eventForm_n14_r0_v;
}

Binding eventForm_n14_r0_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body eventForm_n15 {
    form: ui::BodyForm.Call;
    call: eventForm_n15_call;
}

Call eventForm_n15_call {
    component: traceLine;
    arguments: [eventForm_n15_a_form];
}

Argument eventForm_n15_a_form {
    parameter: "form";
    form: ui::ArgumentForm.Binding;
    value: eventForm_n15_a_form_v;
}

Binding eventForm_n15_a_form_v {
    expression: "form";
    dependencies: ["form"];
}
