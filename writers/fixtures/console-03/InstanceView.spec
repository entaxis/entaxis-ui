spec 0.3

package ui::console;

use ui;

// One instance as a compact card, its name and its state, toned by its name, in its head, every field value or the run error of a field in error by its name, a list as one chip per item, a flag as a chip and an empty text as a muted note, and one disclosure per event that opens its form.
Component instanceView {
    symbol: "InstanceView";
    parameters: [instanceView_p_type, instanceView_p_instance];
    body: instanceView_n0;
}

Parameter instanceView_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Parameter instanceView_p_instance {
    name: "instance";
    valueType: "ui::ServiceInstance";
}

Body instanceView_n0 {
    form: ui::BodyForm.Call;
    call: instanceView_n0_call;
}

Call instanceView_n0_call {
    component: ui::kit::kitCard;
    arguments: [instanceView_n0_a_id];
    slots: [instanceView_n0_children];
}

Argument instanceView_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instance";
}

SlotFill instanceView_n0_children {
    slot: "children";
    content: [instanceView_n1, instanceView_n5, instanceView_n21];
}

Body instanceView_n1 {
    form: ui::BodyForm.Call;
    call: instanceView_n1_call;
}

Call instanceView_n1_call {
    component: ui::kit::kitPanelHeader;
    arguments: [instanceView_n1_a_id];
    slots: [instanceView_n1_children];
}

Argument instanceView_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill instanceView_n1_children {
    slot: "children";
    content: [instanceView_n2, instanceView_n3];
}

Body instanceView_n2 {
    form: ui::BodyForm.Call;
    call: instanceView_n2_call;
}

Call instanceView_n2_call {
    component: ui::kit::kitSectionHeading;
    arguments: [instanceView_n2_a_id, instanceView_n2_a_level];
    slots: [instanceView_n2_children];
}

Argument instanceView_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "id";
}

Argument instanceView_n2_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: instanceView_n2_a_level_v;
}

Binding instanceView_n2_a_level_v {
    expression: "3";
}

SlotFill instanceView_n2_children {
    slot: "children";
    content: [instanceView_n2_text];
}

Body instanceView_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n2_runs;
}

TextRuns instanceView_n2_runs {
    runs: [instanceView_n2_r0];
}

Run instanceView_n2_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n2_r0_v;
}

Binding instanceView_n2_r0_v {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Body instanceView_n3 {
    form: ui::BodyForm.Choose;
    choose: instanceView_n3_choose;
}

Choose instanceView_n3_choose {
    predicate: instanceView_n3_test;
    thenBody: instanceView_n4;
}

Binding instanceView_n3_test {
    expression: "instance.state != \"\"";
    resultType: "Bool";
    dependencies: ["instance.state"];
}

Body instanceView_n4 {
    form: ui::BodyForm.Call;
    call: instanceView_n4_call;
}

Call instanceView_n4_call {
    component: ui::kit::kitBadge;
    arguments: [instanceView_n4_a_id, instanceView_n4_a_tone, instanceView_n4_a_tones];
    slots: [instanceView_n4_children];
}

Argument instanceView_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state";
}

Argument instanceView_n4_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: instanceView_n4_a_tone_v;
}

Binding instanceView_n4_a_tone_v {
    expression: "instance.state";
    dependencies: ["instance.state"];
}

Argument instanceView_n4_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Literal;
    literal: "Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral";
}

SlotFill instanceView_n4_children {
    slot: "children";
    content: [instanceView_n4_text];
}

Body instanceView_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n4_runs;
}

TextRuns instanceView_n4_runs {
    runs: [instanceView_n4_r0];
}

Run instanceView_n4_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n4_r0_v;
}

Binding instanceView_n4_r0_v {
    expression: "instance.state";
    dependencies: ["instance.state"];
}

Body instanceView_n5 {
    form: ui::BodyForm.Call;
    call: instanceView_n5_call;
}

Call instanceView_n5_call {
    component: ui::kit::kitProperties;
    arguments: [instanceView_n5_a_id];
    slots: [instanceView_n5_children];
}

Argument instanceView_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "values";
}

SlotFill instanceView_n5_children {
    slot: "children";
    content: [instanceView_n6, instanceView_n17];
}

Body instanceView_n6 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView_n6_repeat;
}

Repeat instanceView_n6_repeat {
    collection: instanceView_n6_of;
    item: "entry";
    key: instanceView_n7_key;
    body: instanceView_n7;
}

Binding instanceView_n6_of {
    expression: "instance.values";
    resultType: "List";
    dependencies: ["instance.values"];
}

Binding instanceView_n7_key {
    expression: "entry.field";
    dependencies: ["entry.field"];
}

Body instanceView_n7 {
    form: ui::BodyForm.Call;
    call: instanceView_n7_call;
}

Call instanceView_n7_call {
    component: ui::kit::kitProperty;
    arguments: [instanceView_n7_a_id];
    slots: [instanceView_n7_children];
}

Argument instanceView_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill instanceView_n7_children {
    slot: "children";
    content: [instanceView_n8, instanceView_n9];
}

Body instanceView_n8 {
    form: ui::BodyForm.Call;
    call: instanceView_n8_call;
}

Call instanceView_n8_call {
    component: ui::kit::kitPropertyName;
    arguments: [instanceView_n8_a_id];
    slots: [instanceView_n8_children];
}

Argument instanceView_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "field";
}

SlotFill instanceView_n8_children {
    slot: "children";
    content: [instanceView_n8_text];
}

Body instanceView_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n8_runs;
}

TextRuns instanceView_n8_runs {
    runs: [instanceView_n8_r0];
}

Run instanceView_n8_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n8_r0_v;
}

Binding instanceView_n8_r0_v {
    expression: "entry.field";
    dependencies: ["entry.field"];
}

Body instanceView_n9 {
    form: ui::BodyForm.Choose;
    choose: instanceView_n9_choose;
}

Choose instanceView_n9_choose {
    predicate: instanceView_n9_test;
    thenBody: instanceView_n10;
    elseBody: instanceView_n12;
}

Binding instanceView_n9_test {
    expression: "entry.value.kind == \"list\"";
    resultType: "Bool";
    dependencies: ["entry.value.kind"];
}

Body instanceView_n10 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView_n10_repeat;
}

Repeat instanceView_n10_repeat {
    collection: instanceView_n10_of;
    item: "item";
    keyBy: ui::RepeatKey.Index;
    body: instanceView_n11;
}

Binding instanceView_n10_of {
    expression: "entry.value.items";
    resultType: "List";
    dependencies: ["entry.value.items"];
}

Body instanceView_n11 {
    form: ui::BodyForm.Call;
    call: instanceView_n11_call;
}

Call instanceView_n11_call {
    component: ui::kit::kitPropertyChip;
    arguments: [instanceView_n11_a_id];
    slots: [instanceView_n11_children];
}

Argument instanceView_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "item";
}

SlotFill instanceView_n11_children {
    slot: "children";
    content: [instanceView_n11_text];
}

Body instanceView_n11_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n11_runs;
}

TextRuns instanceView_n11_runs {
    runs: [instanceView_n11_r0];
}

Run instanceView_n11_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n11_r0_v;
}

Binding instanceView_n11_r0_v {
    expression: "item";
    dependencies: ["item"];
}

Body instanceView_n12 {
    form: ui::BodyForm.Choose;
    choose: instanceView_n12_choose;
}

Choose instanceView_n12_choose {
    predicate: instanceView_n12_test;
    thenBody: instanceView_n13;
    elseBody: instanceView_n14;
}

Binding instanceView_n12_test {
    expression: "entry.value == \"\"";
    resultType: "Bool";
    dependencies: ["entry.value"];
}

Body instanceView_n13 {
    form: ui::BodyForm.Call;
    call: instanceView_n13_call;
}

Call instanceView_n13_call {
    component: ui::kit::kitPropertyNote;
    arguments: [instanceView_n13_a_id];
    slots: [instanceView_n13_children];
}

Argument instanceView_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "empty";
}

SlotFill instanceView_n13_children {
    slot: "children";
    content: [instanceView_n13_text];
}

Body instanceView_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n13_runs;
}

TextRuns instanceView_n13_runs {
    runs: [instanceView_n13_r0];
}

Run instanceView_n13_r0 {
    form: ui::RunForm.Literal;
    literal: "empty";
}

Body instanceView_n14 {
    form: ui::BodyForm.Choose;
    choose: instanceView_n14_choose;
}

Choose instanceView_n14_choose {
    predicate: instanceView_n14_test;
    thenBody: instanceView_n15;
    elseBody: instanceView_n16;
}

Binding instanceView_n14_test {
    expression: "entry.value.kind == \"bool\"";
    resultType: "Bool";
    dependencies: ["entry.value.kind"];
}

Body instanceView_n15 {
    form: ui::BodyForm.Call;
    call: instanceView_n15_call;
}

Call instanceView_n15_call {
    component: ui::kit::kitPropertyChip;
    arguments: [instanceView_n15_a_id];
    slots: [instanceView_n15_children];
}

Argument instanceView_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "flag";
}

SlotFill instanceView_n15_children {
    slot: "children";
    content: [instanceView_n15_text];
}

Body instanceView_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n15_runs;
}

TextRuns instanceView_n15_runs {
    runs: [instanceView_n15_r0];
}

Run instanceView_n15_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n15_r0_v;
}

Binding instanceView_n15_r0_v {
    expression: "entry.value";
    dependencies: ["entry.value"];
}

Body instanceView_n16 {
    form: ui::BodyForm.Call;
    call: instanceView_n16_call;
}

Call instanceView_n16_call {
    component: ui::kit::kitPropertyValue;
    arguments: [instanceView_n16_a_id];
    slots: [instanceView_n16_children];
}

Argument instanceView_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "shown";
}

SlotFill instanceView_n16_children {
    slot: "children";
    content: [instanceView_n16_text];
}

Body instanceView_n16_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n16_runs;
}

TextRuns instanceView_n16_runs {
    runs: [instanceView_n16_r0];
}

Run instanceView_n16_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n16_r0_v;
}

Binding instanceView_n16_r0_v {
    expression: "entry.value";
    dependencies: ["entry.value"];
}

Body instanceView_n17 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView_n17_repeat;
}

Repeat instanceView_n17_repeat {
    collection: instanceView_n17_of;
    item: "failure";
    key: instanceView_n18_key;
    body: instanceView_n18;
}

Binding instanceView_n17_of {
    expression: "instance.runErrors";
    resultType: "List";
    dependencies: ["instance.runErrors"];
}

Binding instanceView_n18_key {
    expression: "failure.field";
    dependencies: ["failure.field"];
}

Body instanceView_n18 {
    form: ui::BodyForm.Call;
    call: instanceView_n18_call;
}

Call instanceView_n18_call {
    component: ui::kit::kitProperty;
    arguments: [instanceView_n18_a_id];
    slots: [instanceView_n18_children];
}

Argument instanceView_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "run-error";
}

SlotFill instanceView_n18_children {
    slot: "children";
    content: [instanceView_n19, instanceView_n20];
}

Body instanceView_n19 {
    form: ui::BodyForm.Call;
    call: instanceView_n19_call;
}

Call instanceView_n19_call {
    component: ui::kit::kitPropertyName;
    arguments: [instanceView_n19_a_id];
    slots: [instanceView_n19_children];
}

Argument instanceView_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "field";
}

SlotFill instanceView_n19_children {
    slot: "children";
    content: [instanceView_n19_text];
}

Body instanceView_n19_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n19_runs;
}

TextRuns instanceView_n19_runs {
    runs: [instanceView_n19_r0];
}

Run instanceView_n19_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView_n19_r0_v;
}

Binding instanceView_n19_r0_v {
    expression: "failure.field";
    dependencies: ["failure.field"];
}

Body instanceView_n20 {
    form: ui::BodyForm.Call;
    call: instanceView_n20_call;
}

Call instanceView_n20_call {
    component: ui::kit::kitPropertyValue;
    arguments: [instanceView_n20_a_id];
    slots: [instanceView_n20_children];
}

Argument instanceView_n20_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "error";
}

SlotFill instanceView_n20_children {
    slot: "children";
    content: [instanceView_n20_text];
}

Body instanceView_n20_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView_n20_runs;
}

TextRuns instanceView_n20_runs {
    runs: [instanceView_n20_r0, instanceView_n20_r1];
}

Run instanceView_n20_r0 {
    form: ui::RunForm.Literal;
    literal: "run error ";
}

Run instanceView_n20_r1 {
    form: ui::RunForm.Binding;
    binding: instanceView_n20_r1_v;
}

Binding instanceView_n20_r1_v {
    expression: "failure.runError";
    dependencies: ["failure.runError"];
}

Body instanceView_n21 {
    form: ui::BodyForm.Call;
    call: instanceView_n21_call;
}

Call instanceView_n21_call {
    component: ui::kit::kitActionRow;
    arguments: [instanceView_n21_a_id];
    slots: [instanceView_n21_children];
}

Argument instanceView_n21_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "events";
}

SlotFill instanceView_n21_children {
    slot: "children";
    content: [instanceView_n22];
}

Body instanceView_n22 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView_n22_repeat;
}

Repeat instanceView_n22_repeat {
    collection: instanceView_n22_of;
    item: "event";
    key: instanceView_n23_key;
    body: instanceView_n23;
}

Binding instanceView_n22_of {
    expression: "type.events";
    resultType: "List";
    dependencies: ["type.events"];
}

Binding instanceView_n23_key {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body instanceView_n23 {
    form: ui::BodyForm.Call;
    call: instanceView_n23_call;
}

Call instanceView_n23_call {
    component: eventForm;
    arguments: [instanceView_n23_a_type, instanceView_n23_a_instance, instanceView_n23_a_event];
}

Argument instanceView_n23_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: instanceView_n23_a_type_v;
}

Binding instanceView_n23_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Argument instanceView_n23_a_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: instanceView_n23_a_instance_v;
}

Binding instanceView_n23_a_instance_v {
    expression: "instance";
    dependencies: ["instance"];
}

Argument instanceView_n23_a_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: instanceView_n23_a_event_v;
}

Binding instanceView_n23_a_event_v {
    expression: "event";
    dependencies: ["event"];
}
