spec 0.3

package ui::console;

use ui;

// One instance on spec-service/4, its lifecycle state, its params, state fields and lets by name (a let nobody knows shown as unknown), the run error of each let that stopped, and the form of each operation it admits now, with the note unknownNote when whether the operation moves depends on what the form gives.
Component instanceView4 {
    symbol: "InstanceView4";
    parameters: [instanceView4_p_type, instanceView4_p_instance, instanceView4_p_unknownNote];
    body: instanceView4_n0;
}

Parameter instanceView4_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Parameter instanceView4_p_instance {
    name: "instance";
    valueType: "ui::ServiceInstance4";
}

Parameter instanceView4_p_unknownNote {
    name: "unknownNote";
    valueType: "Text";
    default: "depends on your inputs";
}

Body instanceView4_n0 {
    form: ui::BodyForm.Call;
    call: instanceView4_n0_call;
}

Call instanceView4_n0_call {
    component: ui::kit::kitCard;
    arguments: [instanceView4_n0_a_id];
    slots: [instanceView4_n0_children];
}

Argument instanceView4_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instance";
}

SlotFill instanceView4_n0_children {
    slot: "children";
    content: [instanceView4_n1, instanceView4_n5, instanceView4_n16, instanceView4_n25];
}

Body instanceView4_n1 {
    form: ui::BodyForm.Call;
    call: instanceView4_n1_call;
}

Call instanceView4_n1_call {
    component: ui::kit::kitInline;
    arguments: [instanceView4_n1_a_id];
    slots: [instanceView4_n1_children];
}

Argument instanceView4_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill instanceView4_n1_children {
    slot: "children";
    content: [instanceView4_n2, instanceView4_n3];
}

Body instanceView4_n2 {
    form: ui::BodyForm.Call;
    call: instanceView4_n2_call;
}

Call instanceView4_n2_call {
    component: ui::kit::kitSubheading;
    arguments: [instanceView4_n2_a_id];
    slots: [instanceView4_n2_children];
}

Argument instanceView4_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "id";
}

SlotFill instanceView4_n2_children {
    slot: "children";
    content: [instanceView4_n2_text];
}

Body instanceView4_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n2_runs;
}

TextRuns instanceView4_n2_runs {
    runs: [instanceView4_n2_r0];
}

Run instanceView4_n2_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n2_r0_v;
}

Binding instanceView4_n2_r0_v {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Body instanceView4_n3 {
    form: ui::BodyForm.Choose;
    choose: instanceView4_n3_choose;
}

Choose instanceView4_n3_choose {
    predicate: instanceView4_n3_test;
    thenBody: instanceView4_n4;
}

Binding instanceView4_n3_test {
    expression: "instance.lifecycle != \"\"";
    resultType: "Bool";
    dependencies: ["instance.lifecycle"];
}

Body instanceView4_n4 {
    form: ui::BodyForm.Call;
    call: instanceView4_n4_call;
}

Call instanceView4_n4_call {
    component: ui::kit::kitBadge;
    arguments: [instanceView4_n4_a_id];
    slots: [instanceView4_n4_children];
}

Argument instanceView4_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state";
}

SlotFill instanceView4_n4_children {
    slot: "children";
    content: [instanceView4_n4_text];
}

Body instanceView4_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n4_runs;
}

TextRuns instanceView4_n4_runs {
    runs: [instanceView4_n4_r0];
}

Run instanceView4_n4_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n4_r0_v;
}

Binding instanceView4_n4_r0_v {
    expression: "instance.lifecycle";
    dependencies: ["instance.lifecycle"];
}

Body instanceView4_n5 {
    form: ui::BodyForm.Call;
    call: instanceView4_n5_call;
}

Call instanceView4_n5_call {
    component: ui::kit::kitCollection;
    arguments: [instanceView4_n5_a_id, instanceView4_n5_a_label];
    slots: [instanceView4_n5_children];
}

Argument instanceView4_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "values";
}

Argument instanceView4_n5_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Values";
}

SlotFill instanceView4_n5_children {
    slot: "children";
    content: [instanceView4_n6, instanceView4_n8, instanceView4_n10, instanceView4_n12, instanceView4_n14];
}

Body instanceView4_n6 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n6_repeat;
}

Repeat instanceView4_n6_repeat {
    collection: instanceView4_n6_of;
    item: "param";
    key: instanceView_four_key_h;
    body: instanceView4_n7;
}

Binding instanceView4_n6_of {
    expression: "instance.params";
    resultType: "List";
    dependencies: ["instance.params"];
}

Binding instanceView_four_key_h {
    expression: "param.field";
    dependencies: ["param.field"];
}

Body instanceView4_n7 {
    form: ui::BodyForm.Call;
    call: instanceView4_n7_call;
}

Call instanceView4_n7_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n7_a_id];
    slots: [instanceView4_n7_children];
}

Argument instanceView4_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "param";
}

SlotFill instanceView4_n7_children {
    slot: "children";
    content: [instanceView4_n7_text];
}

Body instanceView4_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n7_runs;
}

TextRuns instanceView4_n7_runs {
    runs: [instanceView4_n7_r0, instanceView4_n7_r1, instanceView4_n7_r2];
}

Run instanceView4_n7_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n7_r0_v;
}

Binding instanceView4_n7_r0_v {
    expression: "param.field";
    dependencies: ["param.field"];
}

Run instanceView4_n7_r1 {
    form: ui::RunForm.Literal;
    literal: " = ";
}

Run instanceView4_n7_r2 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n7_r2_v;
}

Binding instanceView4_n7_r2_v {
    expression: "param.value";
    dependencies: ["param.value"];
}

Body instanceView4_n8 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n8_repeat;
}

Repeat instanceView4_n8_repeat {
    collection: instanceView4_n8_of;
    item: "entry";
    key: instanceView_four_key_j;
    body: instanceView4_n9;
}

Binding instanceView4_n8_of {
    expression: "instance.state";
    resultType: "List";
    dependencies: ["instance.state"];
}

Binding instanceView_four_key_j {
    expression: "entry.field";
    dependencies: ["entry.field"];
}

Body instanceView4_n9 {
    form: ui::BodyForm.Call;
    call: instanceView4_n9_call;
}

Call instanceView4_n9_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n9_a_id];
    slots: [instanceView4_n9_children];
}

Argument instanceView4_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill instanceView4_n9_children {
    slot: "children";
    content: [instanceView4_n9_text];
}

Body instanceView4_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n9_runs;
}

TextRuns instanceView4_n9_runs {
    runs: [instanceView4_n9_r0, instanceView4_n9_r1, instanceView4_n9_r2];
}

Run instanceView4_n9_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n9_r0_v;
}

Binding instanceView4_n9_r0_v {
    expression: "entry.field";
    dependencies: ["entry.field"];
}

Run instanceView4_n9_r1 {
    form: ui::RunForm.Literal;
    literal: " = ";
}

Run instanceView4_n9_r2 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n9_r2_v;
}

Binding instanceView4_n9_r2_v {
    expression: "entry.value";
    dependencies: ["entry.value"];
}

Body instanceView4_n10 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n10_repeat;
}

Repeat instanceView4_n10_repeat {
    collection: instanceView4_n10_of;
    item: "computed";
    key: instanceView_four_key_l;
    body: instanceView4_n11;
}

Binding instanceView4_n10_of {
    expression: "instance.lets";
    resultType: "List";
    dependencies: ["instance.lets"];
}

Binding instanceView_four_key_l {
    expression: "computed.field";
    dependencies: ["computed.field"];
}

Body instanceView4_n11 {
    form: ui::BodyForm.Call;
    call: instanceView4_n11_call;
}

Call instanceView4_n11_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n11_a_id];
    slots: [instanceView4_n11_children];
}

Argument instanceView4_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "let";
}

SlotFill instanceView4_n11_children {
    slot: "children";
    content: [instanceView4_n11_text];
}

Body instanceView4_n11_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n11_runs;
}

TextRuns instanceView4_n11_runs {
    runs: [instanceView4_n11_r0, instanceView4_n11_r1, instanceView4_n11_r2];
}

Run instanceView4_n11_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n11_r0_v;
}

Binding instanceView4_n11_r0_v {
    expression: "computed.field";
    dependencies: ["computed.field"];
}

Run instanceView4_n11_r1 {
    form: ui::RunForm.Literal;
    literal: " = ";
}

Run instanceView4_n11_r2 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n11_r2_v;
}

Binding instanceView4_n11_r2_v {
    expression: "computed.value";
    dependencies: ["computed.value"];
}

Body instanceView4_n12 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n12_repeat;
}

Repeat instanceView4_n12_repeat {
    collection: instanceView4_n12_of;
    item: "recordField";
    key: instanceView_four_key_n;
    body: instanceView4_n13;
}

Binding instanceView4_n12_of {
    expression: "instance.fields";
    resultType: "List";
    dependencies: ["instance.fields"];
}

Binding instanceView_four_key_n {
    expression: "recordField.field";
    dependencies: ["recordField.field"];
}

Body instanceView4_n13 {
    form: ui::BodyForm.Call;
    call: instanceView4_n13_call;
}

Call instanceView4_n13_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n13_a_id];
    slots: [instanceView4_n13_children];
}

Argument instanceView4_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "field";
}

SlotFill instanceView4_n13_children {
    slot: "children";
    content: [instanceView4_n13_text];
}

Body instanceView4_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n13_runs;
}

TextRuns instanceView4_n13_runs {
    runs: [instanceView4_n13_r0, instanceView4_n13_r1, instanceView4_n13_r2];
}

Run instanceView4_n13_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n13_r0_v;
}

Binding instanceView4_n13_r0_v {
    expression: "recordField.field";
    dependencies: ["recordField.field"];
}

Run instanceView4_n13_r1 {
    form: ui::RunForm.Literal;
    literal: " = ";
}

Run instanceView4_n13_r2 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n13_r2_v;
}

Binding instanceView4_n13_r2_v {
    expression: "recordField.value";
    dependencies: ["recordField.value"];
}

Body instanceView4_n14 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n14_repeat;
}

Repeat instanceView4_n14_repeat {
    collection: instanceView4_n14_of;
    item: "failure";
    key: instanceView_four_key_p;
    body: instanceView4_n15;
}

Binding instanceView4_n14_of {
    expression: "instance.runErrors";
    resultType: "List";
    dependencies: ["instance.runErrors"];
}

Binding instanceView_four_key_p {
    expression: "failure.field";
    dependencies: ["failure.field"];
}

Body instanceView4_n15 {
    form: ui::BodyForm.Call;
    call: instanceView4_n15_call;
}

Call instanceView4_n15_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n15_a_id];
    slots: [instanceView4_n15_children];
}

Argument instanceView4_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "run-error";
}

SlotFill instanceView4_n15_children {
    slot: "children";
    content: [instanceView4_n15_text];
}

Body instanceView4_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n15_runs;
}

TextRuns instanceView4_n15_runs {
    runs: [instanceView4_n15_r0, instanceView4_n15_r1, instanceView4_n15_r2, instanceView4_n15_r3, instanceView4_n15_r4];
}

Run instanceView4_n15_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n15_r0_v;
}

Binding instanceView4_n15_r0_v {
    expression: "failure.field";
    dependencies: ["failure.field"];
}

Run instanceView4_n15_r1 {
    form: ui::RunForm.Literal;
    literal: ": run error ";
}

Run instanceView4_n15_r2 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n15_r2_v;
}

Binding instanceView4_n15_r2_v {
    expression: "failure.runError.code";
    dependencies: ["failure.runError.code"];
}

Run instanceView4_n15_r3 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run instanceView4_n15_r4 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n15_r4_v;
}

Binding instanceView4_n15_r4_v {
    expression: "failure.runError.message";
    dependencies: ["failure.runError.message"];
}

Body instanceView4_n16 {
    form: ui::BodyForm.Call;
    call: instanceView4_n16_call;
}

Call instanceView4_n16_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n16_a_id];
    slots: [instanceView4_n16_children];
}

Argument instanceView4_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "commands";
}

SlotFill instanceView4_n16_children {
    slot: "children";
    content: [instanceView4_n17];
}

Body instanceView4_n17 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n17_repeat;
}

Repeat instanceView4_n17_repeat {
    collection: instanceView4_n17_of;
    item: "command";
    key: instanceView_four_key_s;
    body: instanceView4_n18;
}

Binding instanceView4_n17_of {
    expression: "instance.commands";
    resultType: "List";
    dependencies: ["instance.commands"];
}

Binding instanceView_four_key_s {
    expression: "command.name";
    dependencies: ["command.name"];
}

Body instanceView4_n18 {
    form: ui::BodyForm.Call;
    call: instanceView4_n18_call;
}

Call instanceView4_n18_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n18_a_id];
    slots: [instanceView4_n18_children];
}

Argument instanceView4_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "command";
}

SlotFill instanceView4_n18_children {
    slot: "children";
    content: [instanceView4_n19, instanceView4_n21];
}

Body instanceView4_n19 {
    form: ui::BodyForm.Choose;
    choose: instanceView4_n19_choose;
}

Choose instanceView4_n19_choose {
    predicate: instanceView4_n19_test;
    thenBody: instanceView4_n20;
}

Binding instanceView4_n19_test {
    expression: "command.unknown";
    resultType: "Bool";
    dependencies: ["command.unknown"];
}

Body instanceView4_n20 {
    form: ui::BodyForm.Call;
    call: instanceView4_n20_call;
}

Call instanceView4_n20_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n20_a_id];
    slots: [instanceView4_n20_children];
}

Argument instanceView4_n20_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "unknown";
}

SlotFill instanceView4_n20_children {
    slot: "children";
    content: [instanceView4_n20_text];
}

Body instanceView4_n20_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n20_runs;
}

TextRuns instanceView4_n20_runs {
    runs: [instanceView4_n20_r0];
}

Run instanceView4_n20_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n20_r0_v;
}

Binding instanceView4_n20_r0_v {
    expression: "unknownNote";
    dependencies: ["unknownNote"];
}

Body instanceView4_n21 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n21_repeat;
}

Repeat instanceView4_n21_repeat {
    collection: instanceView4_n21_of;
    item: "event";
    key: instanceView_four_key_w;
    body: instanceView4_n22;
}

Binding instanceView4_n21_of {
    expression: "type.events";
    resultType: "List";
    dependencies: ["type.events"];
}

Binding instanceView_four_key_w {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body instanceView4_n22 {
    form: ui::BodyForm.Call;
    call: instanceView4_n22_call;
}

Call instanceView4_n22_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n22_a_id];
    slots: [instanceView4_n22_children];
}

Argument instanceView4_n22_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "operation";
}

SlotFill instanceView4_n22_children {
    slot: "children";
    content: [instanceView4_n23];
}

Body instanceView4_n23 {
    form: ui::BodyForm.Choose;
    choose: instanceView4_n23_choose;
}

Choose instanceView4_n23_choose {
    predicate: instanceView4_n23_test;
    thenBody: instanceView4_n24;
}

Binding instanceView4_n23_test {
    expression: "event.name == command.name";
    resultType: "Bool";
    dependencies: ["event.name", "command.name"];
}

Body instanceView4_n24 {
    form: ui::BodyForm.Call;
    call: instanceView4_n24_call;
}

Call instanceView4_n24_call {
    component: eventForm4;
    arguments: [instanceView4_n24_a_type, instanceView4_n24_a_instance, instanceView4_n24_a_event];
}

Argument instanceView4_n24_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n24_a_type_v;
}

Binding instanceView4_n24_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Argument instanceView4_n24_a_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n24_a_instance_v;
}

Binding instanceView4_n24_a_instance_v {
    expression: "instance";
    dependencies: ["instance"];
}

Argument instanceView4_n24_a_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n24_a_event_v;
}

Binding instanceView4_n24_a_event_v {
    expression: "event";
    dependencies: ["event"];
}

Body instanceView4_n25 {
    form: ui::BodyForm.Call;
    call: instanceView4_n25_call;
}

Call instanceView4_n25_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n25_a_id];
    slots: [instanceView4_n25_children];
}

Argument instanceView4_n25_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "queries";
}

SlotFill instanceView4_n25_children {
    slot: "children";
    content: [instanceView4_n26];
}

Body instanceView4_n26 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n26_repeat;
}

Repeat instanceView4_n26_repeat {
    collection: instanceView4_n26_of;
    item: "query";
    key: instanceView_four_key_ab;
    body: instanceView4_n27;
}

Binding instanceView4_n26_of {
    expression: "instance.queries";
    resultType: "List";
    dependencies: ["instance.queries"];
}

Binding instanceView_four_key_ab {
    expression: "query.name";
    dependencies: ["query.name"];
}

Body instanceView4_n27 {
    form: ui::BodyForm.Call;
    call: instanceView4_n27_call;
}

Call instanceView4_n27_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n27_a_id];
    slots: [instanceView4_n27_children];
}

Argument instanceView4_n27_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "query";
}

SlotFill instanceView4_n27_children {
    slot: "children";
    content: [instanceView4_n28, instanceView4_n30];
}

Body instanceView4_n28 {
    form: ui::BodyForm.Choose;
    choose: instanceView4_n28_choose;
}

Choose instanceView4_n28_choose {
    predicate: instanceView4_n28_test;
    thenBody: instanceView4_n29;
}

Binding instanceView4_n28_test {
    expression: "query.unknown";
    resultType: "Bool";
    dependencies: ["query.unknown"];
}

Body instanceView4_n29 {
    form: ui::BodyForm.Call;
    call: instanceView4_n29_call;
}

Call instanceView4_n29_call {
    component: ui::kit::kitParagraph;
    arguments: [instanceView4_n29_a_id];
    slots: [instanceView4_n29_children];
}

Argument instanceView4_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "unknown";
}

SlotFill instanceView4_n29_children {
    slot: "children";
    content: [instanceView4_n29_text];
}

Body instanceView4_n29_text {
    form: ui::BodyForm.TextRuns;
    runs: instanceView4_n29_runs;
}

TextRuns instanceView4_n29_runs {
    runs: [instanceView4_n29_r0];
}

Run instanceView4_n29_r0 {
    form: ui::RunForm.Binding;
    binding: instanceView4_n29_r0_v;
}

Binding instanceView4_n29_r0_v {
    expression: "unknownNote";
    dependencies: ["unknownNote"];
}

Body instanceView4_n30 {
    form: ui::BodyForm.Repeat;
    repeat: instanceView4_n30_repeat;
}

Repeat instanceView4_n30_repeat {
    collection: instanceView4_n30_of;
    item: "event";
    key: instanceView_four_key_af;
    body: instanceView4_n31;
}

Binding instanceView4_n30_of {
    expression: "type.events";
    resultType: "List";
    dependencies: ["type.events"];
}

Binding instanceView_four_key_af {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body instanceView4_n31 {
    form: ui::BodyForm.Call;
    call: instanceView4_n31_call;
}

Call instanceView4_n31_call {
    component: ui::kit::kitStack;
    arguments: [instanceView4_n31_a_id];
    slots: [instanceView4_n31_children];
}

Argument instanceView4_n31_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "operation";
}

SlotFill instanceView4_n31_children {
    slot: "children";
    content: [instanceView4_n32];
}

Body instanceView4_n32 {
    form: ui::BodyForm.Choose;
    choose: instanceView4_n32_choose;
}

Choose instanceView4_n32_choose {
    predicate: instanceView4_n32_test;
    thenBody: instanceView4_n33;
}

Binding instanceView4_n32_test {
    expression: "event.name == query.name";
    resultType: "Bool";
    dependencies: ["event.name", "query.name"];
}

Body instanceView4_n33 {
    form: ui::BodyForm.Call;
    call: instanceView4_n33_call;
}

Call instanceView4_n33_call {
    component: eventForm4;
    arguments: [instanceView4_n33_a_type, instanceView4_n33_a_instance, instanceView4_n33_a_event];
}

Argument instanceView4_n33_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n33_a_type_v;
}

Binding instanceView4_n33_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Argument instanceView4_n33_a_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n33_a_instance_v;
}

Binding instanceView4_n33_a_instance_v {
    expression: "instance";
    dependencies: ["instance"];
}

Argument instanceView4_n33_a_event {
    parameter: "event";
    form: ui::ArgumentForm.Binding;
    value: instanceView4_n33_a_event_v;
}

Binding instanceView4_n33_a_event_v {
    expression: "event";
    dependencies: ["event"];
}
