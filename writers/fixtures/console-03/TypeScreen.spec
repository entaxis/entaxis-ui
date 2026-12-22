spec 0.3

package ui::console;

use ui;

// One service type, a toolbar of its facts, its declaration from the model in panels and its instances from the service as a grid of cards under the status of their read, read from spec-service/4 when the service is built from spec-model/2; the messages of a failed read name its status, code, reason or detail.
Component typeScreen {
    symbol: "TypeScreen";
    parameters: [typeScreen_p_type];
    body: typeScreen_n0;
}

Parameter typeScreen_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Body typeScreen_n0 {
    form: ui::BodyForm.Call;
    call: typeScreen_n0_call;
}

Call typeScreen_n0_call {
    component: ui::kit::kitStack;
    arguments: [typeScreen_n0_a_id];
    slots: [typeScreen_n0_children];
}

Argument typeScreen_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "screen";
}

SlotFill typeScreen_n0_children {
    slot: "children";
    content: [typeScreen_n1, typeScreen_n10, typeScreen_n11];
}

Body typeScreen_n1 {
    form: ui::BodyForm.Call;
    call: typeScreen_n1_call;
}

Call typeScreen_n1_call {
    component: ui::kit::kitToolbar;
    arguments: [typeScreen_n1_a_id];
    slots: [typeScreen_n1_children];
}

Argument typeScreen_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "toolbar";
}

SlotFill typeScreen_n1_children {
    slot: "children";
    content: [typeScreen_n2, typeScreen_n3, typeScreen_n6];
}

Body typeScreen_n2 {
    form: ui::BodyForm.Call;
    call: typeScreen_n2_call;
}

Call typeScreen_n2_call {
    component: ui::kit::kitSubheading;
    arguments: [typeScreen_n2_a_id];
    slots: [typeScreen_n2_children];
}

Argument typeScreen_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill typeScreen_n2_children {
    slot: "children";
    content: [typeScreen_n2_text];
}

Body typeScreen_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n2_runs;
}

TextRuns typeScreen_n2_runs {
    runs: [typeScreen_n2_r0];
}

Run typeScreen_n2_r0 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n2_r0_v;
}

Binding typeScreen_n2_r0_v {
    expression: "type.name";
    dependencies: ["type.name"];
}

Body typeScreen_n3 {
    form: ui::BodyForm.Call;
    call: typeScreen_n3_call;
}

Call typeScreen_n3_call {
    component: ui::kit::kitStatTile;
    arguments: [typeScreen_n3_a_id];
    slots: [typeScreen_n3_children];
}

Argument typeScreen_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "path";
}

SlotFill typeScreen_n3_children {
    slot: "children";
    content: [typeScreen_n4, typeScreen_n5];
}

Body typeScreen_n4 {
    form: ui::BodyForm.Call;
    call: typeScreen_n4_call;
}

Call typeScreen_n4_call {
    component: ui::kit::kitLabel;
    arguments: [typeScreen_n4_a_id];
    slots: [typeScreen_n4_children];
}

Argument typeScreen_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "label";
}

SlotFill typeScreen_n4_children {
    slot: "children";
    content: [typeScreen_n4_text];
}

Body typeScreen_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n4_runs;
}

TextRuns typeScreen_n4_runs {
    runs: [typeScreen_n4_r0];
}

Run typeScreen_n4_r0 {
    form: ui::RunForm.Literal;
    literal: "Path";
}

Body typeScreen_n5 {
    form: ui::BodyForm.Call;
    call: typeScreen_n5_call;
}

Call typeScreen_n5_call {
    component: ui::kit::kitParagraph;
    arguments: [typeScreen_n5_a_id];
    slots: [typeScreen_n5_children];
}

Argument typeScreen_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill typeScreen_n5_children {
    slot: "children";
    content: [typeScreen_n5_text];
}

Body typeScreen_n5_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n5_runs;
}

TextRuns typeScreen_n5_runs {
    runs: [typeScreen_n5_r0];
}

Run typeScreen_n5_r0 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n5_r0_v;
}

Binding typeScreen_n5_r0_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

Body typeScreen_n6 {
    form: ui::BodyForm.Choose;
    choose: typeScreen_n6_choose;
}

Choose typeScreen_n6_choose {
    predicate: typeScreen_n6_test;
    thenBody: typeScreen_n7;
}

Binding typeScreen_n6_test {
    expression: "type.stateField != \"\"";
    resultType: "Bool";
    dependencies: ["type.stateField"];
}

Body typeScreen_n7 {
    form: ui::BodyForm.Call;
    call: typeScreen_n7_call;
}

Call typeScreen_n7_call {
    component: ui::kit::kitStatTile;
    arguments: [typeScreen_n7_a_id];
    slots: [typeScreen_n7_children];
}

Argument typeScreen_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state-field";
}

SlotFill typeScreen_n7_children {
    slot: "children";
    content: [typeScreen_n8, typeScreen_n9];
}

Body typeScreen_n8 {
    form: ui::BodyForm.Call;
    call: typeScreen_n8_call;
}

Call typeScreen_n8_call {
    component: ui::kit::kitLabel;
    arguments: [typeScreen_n8_a_id];
    slots: [typeScreen_n8_children];
}

Argument typeScreen_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "label";
}

SlotFill typeScreen_n8_children {
    slot: "children";
    content: [typeScreen_n8_text];
}

Body typeScreen_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n8_runs;
}

TextRuns typeScreen_n8_runs {
    runs: [typeScreen_n8_r0];
}

Run typeScreen_n8_r0 {
    form: ui::RunForm.Literal;
    literal: "State field";
}

Body typeScreen_n9 {
    form: ui::BodyForm.Call;
    call: typeScreen_n9_call;
}

Call typeScreen_n9_call {
    component: ui::kit::kitParagraph;
    arguments: [typeScreen_n9_a_id];
    slots: [typeScreen_n9_children];
}

Argument typeScreen_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill typeScreen_n9_children {
    slot: "children";
    content: [typeScreen_n9_text];
}

Body typeScreen_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n9_runs;
}

TextRuns typeScreen_n9_runs {
    runs: [typeScreen_n9_r0];
}

Run typeScreen_n9_r0 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n9_r0_v;
}

Binding typeScreen_n9_r0_v {
    expression: "type.stateField";
    dependencies: ["type.stateField"];
}

Body typeScreen_n10 {
    form: ui::BodyForm.Call;
    call: typeScreen_n10_call;
}

Call typeScreen_n10_call {
    component: typeView;
    arguments: [typeScreen_n10_a_type];
}

Argument typeScreen_n10_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n10_a_type_v;
}

Binding typeScreen_n10_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Body typeScreen_n11 {
    form: ui::BodyForm.Choose;
    choose: typeScreen_n11_choose;
}

Choose typeScreen_n11_choose {
    predicate: typeScreen_n11_test;
    thenBody: typeScreen_n12;
    elseBody: typeScreen_n22;
}

Binding typeScreen_n11_test {
    expression: "type.model == SpecModel2";
    resultType: "Bool";
    dependencies: ["type.model"];
}

Body typeScreen_n12 {
    form: ui::BodyForm.Query;
    query: typeScreen_n12_query;
}

Query typeScreen_n12_query {
    source: instances4;
    arguments: [typeScreen_n12_a_path];
    as: "list";
    body: typeScreen_n13;
    messages: [typeScreen_n12_httpMessage, typeScreen_n12_httpTextMessage, typeScreen_n12_httpEmptyMessage, typeScreen_n12_networkMessage, typeScreen_n12_answerMessage, typeScreen_n12_inputMessage];
}

Argument typeScreen_n12_a_path {
    parameter: "path";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n12_a_path_v;
}

Binding typeScreen_n12_a_path_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

MessageText typeScreen_n12_httpMessage {
    code: "http";
    text: typeScreen_n12_httpMessage_text;
}

TextRuns typeScreen_n12_httpMessage_text {
    runs: [typeScreen_n12_httpMessage_text_r0];
}

Run typeScreen_n12_httpMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {code}: {error}";
}

MessageText typeScreen_n12_httpTextMessage {
    code: "httpText";
    text: typeScreen_n12_httpTextMessage_text;
}

TextRuns typeScreen_n12_httpTextMessage_text {
    runs: [typeScreen_n12_httpTextMessage_text_r0];
}

Run typeScreen_n12_httpTextMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {text}";
}

MessageText typeScreen_n12_httpEmptyMessage {
    code: "httpEmpty";
    text: typeScreen_n12_httpEmptyMessage_text;
}

TextRuns typeScreen_n12_httpEmptyMessage_text {
    runs: [typeScreen_n12_httpEmptyMessage_text_r0];
}

Run typeScreen_n12_httpEmptyMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}";
}

MessageText typeScreen_n12_networkMessage {
    code: "network";
    text: typeScreen_n12_networkMessage_text;
}

TextRuns typeScreen_n12_networkMessage_text {
    runs: [typeScreen_n12_networkMessage_text_r0];
}

Run typeScreen_n12_networkMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "network: {reason}";
}

MessageText typeScreen_n12_answerMessage {
    code: "answer";
    text: typeScreen_n12_answerMessage_text;
}

TextRuns typeScreen_n12_answerMessage_text {
    runs: [typeScreen_n12_answerMessage_text_r0];
}

Run typeScreen_n12_answerMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad answer: {detail}";
}

MessageText typeScreen_n12_inputMessage {
    code: "input";
    text: typeScreen_n12_inputMessage_text;
}

TextRuns typeScreen_n12_inputMessage_text {
    runs: [typeScreen_n12_inputMessage_text_r0];
}

Run typeScreen_n12_inputMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad input: {detail}";
}

Body typeScreen_n13 {
    form: ui::BodyForm.Call;
    call: typeScreen_n13_call;
}

Call typeScreen_n13_call {
    component: ui::kit::kitStack;
    arguments: [typeScreen_n13_a_id];
    slots: [typeScreen_n13_children];
}

Argument typeScreen_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "live";
}

SlotFill typeScreen_n13_children {
    slot: "children";
    content: [typeScreen_n14, typeScreen_n17, typeScreen_n19];
}

Body typeScreen_n14 {
    form: ui::BodyForm.Call;
    call: typeScreen_n14_call;
}

Call typeScreen_n14_call {
    component: ui::kit::kitPanelHeader;
    arguments: [typeScreen_n14_a_id];
    slots: [typeScreen_n14_children];
}

Argument typeScreen_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances-head";
}

SlotFill typeScreen_n14_children {
    slot: "children";
    content: [typeScreen_n15, typeScreen_n16];
}

Body typeScreen_n15 {
    form: ui::BodyForm.Call;
    call: typeScreen_n15_call;
}

Call typeScreen_n15_call {
    component: ui::kit::kitSectionHeading;
    arguments: [typeScreen_n15_a_id, typeScreen_n15_a_level];
    slots: [typeScreen_n15_children];
}

Argument typeScreen_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances-title";
}

Argument typeScreen_n15_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n15_a_level_v;
}

Binding typeScreen_n15_a_level_v {
    expression: "3";
}

SlotFill typeScreen_n15_children {
    slot: "children";
    content: [typeScreen_n15_text];
}

Body typeScreen_n15_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n15_runs;
}

TextRuns typeScreen_n15_runs {
    runs: [typeScreen_n15_r0];
}

Run typeScreen_n15_r0 {
    form: ui::RunForm.Literal;
    literal: "Instances";
}

Body typeScreen_n16 {
    form: ui::BodyForm.Call;
    call: typeScreen_n16_call;
}

Call typeScreen_n16_call {
    component: ui::kit::kitStatus;
    arguments: [typeScreen_n16_a_id];
    slots: [typeScreen_n16_children];
}

Argument typeScreen_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "read";
}

SlotFill typeScreen_n16_children {
    slot: "children";
    content: [typeScreen_n16_text];
}

Body typeScreen_n16_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n16_runs;
}

TextRuns typeScreen_n16_runs {
    runs: [typeScreen_n16_r0];
}

Run typeScreen_n16_r0 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n16_r0_v;
}

Binding typeScreen_n16_r0_v {
    expression: "list.phase";
    dependencies: ["list.phase"];
}

Body typeScreen_n17 {
    form: ui::BodyForm.Choose;
    choose: typeScreen_n17_choose;
}

Choose typeScreen_n17_choose {
    predicate: typeScreen_n17_test;
    thenBody: typeScreen_n18;
}

Binding typeScreen_n17_test {
    expression: "list.phase == Failed";
    resultType: "Bool";
    dependencies: ["list.phase"];
}

Body typeScreen_n18 {
    form: ui::BodyForm.Call;
    call: typeScreen_n18_call;
}

Call typeScreen_n18_call {
    component: ui::kit::kitAccessNotice;
    arguments: [typeScreen_n18_a_id];
    slots: [typeScreen_n18_children];
}

Argument typeScreen_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "read-error";
}

SlotFill typeScreen_n18_children {
    slot: "children";
    content: [typeScreen_n18_text];
}

Body typeScreen_n18_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n18_runs;
}

TextRuns typeScreen_n18_runs {
    runs: [typeScreen_n18_r0, typeScreen_n18_r1, typeScreen_n18_r2, typeScreen_n18_r3];
}

Run typeScreen_n18_r0 {
    form: ui::RunForm.Literal;
    literal: "Could not read ";
}

Run typeScreen_n18_r1 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n18_r1_v;
}

Binding typeScreen_n18_r1_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

Run typeScreen_n18_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run typeScreen_n18_r3 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n18_r3_v;
}

Binding typeScreen_n18_r3_v {
    expression: "list.error";
    dependencies: ["list.error"];
}

Body typeScreen_n19 {
    form: ui::BodyForm.Call;
    call: typeScreen_n19_call;
}

Call typeScreen_n19_call {
    component: ui::kit::kitCardGrid;
    arguments: [typeScreen_n19_a_id, typeScreen_n19_a_label];
    slots: [typeScreen_n19_children];
}

Argument typeScreen_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances";
}

Argument typeScreen_n19_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n19_a_label_v;
}

Binding typeScreen_n19_a_label_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

SlotFill typeScreen_n19_children {
    slot: "children";
    content: [typeScreen_n20];
}

Body typeScreen_n20 {
    form: ui::BodyForm.Repeat;
    repeat: typeScreen_n20_repeat;
}

Repeat typeScreen_n20_repeat {
    collection: typeScreen_n20_of;
    item: "instance";
    key: typeScreen_n21_key;
    body: typeScreen_n21;
}

Binding typeScreen_n20_of {
    expression: "list.data";
    resultType: "List";
    dependencies: ["list.data"];
}

Binding typeScreen_n21_key {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Body typeScreen_n21 {
    form: ui::BodyForm.Call;
    call: typeScreen_n21_call;
}

Call typeScreen_n21_call {
    component: instanceView4;
    arguments: [typeScreen_n21_a_type, typeScreen_n21_a_instance];
}

Argument typeScreen_n21_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n21_a_type_v;
}

Binding typeScreen_n21_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Argument typeScreen_n21_a_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n21_a_instance_v;
}

Binding typeScreen_n21_a_instance_v {
    expression: "instance";
    dependencies: ["instance"];
}

Body typeScreen_n22 {
    form: ui::BodyForm.Query;
    query: typeScreen_n22_query;
}

Query typeScreen_n22_query {
    source: instances;
    arguments: [typeScreen_n22_a_path];
    as: "list";
    body: typeScreen_n23;
    messages: [typeScreen_n22_httpMessage, typeScreen_n22_httpTextMessage, typeScreen_n22_httpEmptyMessage, typeScreen_n22_networkMessage, typeScreen_n22_answerMessage, typeScreen_n22_inputMessage];
}

Argument typeScreen_n22_a_path {
    parameter: "path";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n22_a_path_v;
}

Binding typeScreen_n22_a_path_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

MessageText typeScreen_n22_httpMessage {
    code: "http";
    text: typeScreen_n22_httpMessage_text;
}

TextRuns typeScreen_n22_httpMessage_text {
    runs: [typeScreen_n22_httpMessage_text_r0];
}

Run typeScreen_n22_httpMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {code}: {error}";
}

MessageText typeScreen_n22_httpTextMessage {
    code: "httpText";
    text: typeScreen_n22_httpTextMessage_text;
}

TextRuns typeScreen_n22_httpTextMessage_text {
    runs: [typeScreen_n22_httpTextMessage_text_r0];
}

Run typeScreen_n22_httpTextMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {text}";
}

MessageText typeScreen_n22_httpEmptyMessage {
    code: "httpEmpty";
    text: typeScreen_n22_httpEmptyMessage_text;
}

TextRuns typeScreen_n22_httpEmptyMessage_text {
    runs: [typeScreen_n22_httpEmptyMessage_text_r0];
}

Run typeScreen_n22_httpEmptyMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}";
}

MessageText typeScreen_n22_networkMessage {
    code: "network";
    text: typeScreen_n22_networkMessage_text;
}

TextRuns typeScreen_n22_networkMessage_text {
    runs: [typeScreen_n22_networkMessage_text_r0];
}

Run typeScreen_n22_networkMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "network: {reason}";
}

MessageText typeScreen_n22_answerMessage {
    code: "answer";
    text: typeScreen_n22_answerMessage_text;
}

TextRuns typeScreen_n22_answerMessage_text {
    runs: [typeScreen_n22_answerMessage_text_r0];
}

Run typeScreen_n22_answerMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad answer: {detail}";
}

MessageText typeScreen_n22_inputMessage {
    code: "input";
    text: typeScreen_n22_inputMessage_text;
}

TextRuns typeScreen_n22_inputMessage_text {
    runs: [typeScreen_n22_inputMessage_text_r0];
}

Run typeScreen_n22_inputMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad input: {detail}";
}

Body typeScreen_n23 {
    form: ui::BodyForm.Call;
    call: typeScreen_n23_call;
}

Call typeScreen_n23_call {
    component: ui::kit::kitStack;
    arguments: [typeScreen_n23_a_id];
    slots: [typeScreen_n23_children];
}

Argument typeScreen_n23_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "live";
}

SlotFill typeScreen_n23_children {
    slot: "children";
    content: [typeScreen_n24, typeScreen_n27, typeScreen_n29];
}

Body typeScreen_n24 {
    form: ui::BodyForm.Call;
    call: typeScreen_n24_call;
}

Call typeScreen_n24_call {
    component: ui::kit::kitPanelHeader;
    arguments: [typeScreen_n24_a_id];
    slots: [typeScreen_n24_children];
}

Argument typeScreen_n24_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances-head";
}

SlotFill typeScreen_n24_children {
    slot: "children";
    content: [typeScreen_n25, typeScreen_n26];
}

Body typeScreen_n25 {
    form: ui::BodyForm.Call;
    call: typeScreen_n25_call;
}

Call typeScreen_n25_call {
    component: ui::kit::kitSectionHeading;
    arguments: [typeScreen_n25_a_id, typeScreen_n25_a_level];
    slots: [typeScreen_n25_children];
}

Argument typeScreen_n25_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances-title";
}

Argument typeScreen_n25_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n25_a_level_v;
}

Binding typeScreen_n25_a_level_v {
    expression: "3";
}

SlotFill typeScreen_n25_children {
    slot: "children";
    content: [typeScreen_n25_text];
}

Body typeScreen_n25_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n25_runs;
}

TextRuns typeScreen_n25_runs {
    runs: [typeScreen_n25_r0];
}

Run typeScreen_n25_r0 {
    form: ui::RunForm.Literal;
    literal: "Instances";
}

Body typeScreen_n26 {
    form: ui::BodyForm.Call;
    call: typeScreen_n26_call;
}

Call typeScreen_n26_call {
    component: ui::kit::kitStatus;
    arguments: [typeScreen_n26_a_id];
    slots: [typeScreen_n26_children];
}

Argument typeScreen_n26_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "read";
}

SlotFill typeScreen_n26_children {
    slot: "children";
    content: [typeScreen_n26_text];
}

Body typeScreen_n26_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n26_runs;
}

TextRuns typeScreen_n26_runs {
    runs: [typeScreen_n26_r0];
}

Run typeScreen_n26_r0 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n26_r0_v;
}

Binding typeScreen_n26_r0_v {
    expression: "list.phase";
    dependencies: ["list.phase"];
}

Body typeScreen_n27 {
    form: ui::BodyForm.Choose;
    choose: typeScreen_n27_choose;
}

Choose typeScreen_n27_choose {
    predicate: typeScreen_n27_test;
    thenBody: typeScreen_n28;
}

Binding typeScreen_n27_test {
    expression: "list.phase == Failed";
    resultType: "Bool";
    dependencies: ["list.phase"];
}

Body typeScreen_n28 {
    form: ui::BodyForm.Call;
    call: typeScreen_n28_call;
}

Call typeScreen_n28_call {
    component: ui::kit::kitAccessNotice;
    arguments: [typeScreen_n28_a_id];
    slots: [typeScreen_n28_children];
}

Argument typeScreen_n28_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "read-error";
}

SlotFill typeScreen_n28_children {
    slot: "children";
    content: [typeScreen_n28_text];
}

Body typeScreen_n28_text {
    form: ui::BodyForm.TextRuns;
    runs: typeScreen_n28_runs;
}

TextRuns typeScreen_n28_runs {
    runs: [typeScreen_n28_r0, typeScreen_n28_r1, typeScreen_n28_r2, typeScreen_n28_r3];
}

Run typeScreen_n28_r0 {
    form: ui::RunForm.Literal;
    literal: "Could not read ";
}

Run typeScreen_n28_r1 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n28_r1_v;
}

Binding typeScreen_n28_r1_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

Run typeScreen_n28_r2 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run typeScreen_n28_r3 {
    form: ui::RunForm.Binding;
    binding: typeScreen_n28_r3_v;
}

Binding typeScreen_n28_r3_v {
    expression: "list.error";
    dependencies: ["list.error"];
}

Body typeScreen_n29 {
    form: ui::BodyForm.Call;
    call: typeScreen_n29_call;
}

Call typeScreen_n29_call {
    component: ui::kit::kitCardGrid;
    arguments: [typeScreen_n29_a_id, typeScreen_n29_a_label];
    slots: [typeScreen_n29_children];
}

Argument typeScreen_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "instances";
}

Argument typeScreen_n29_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n29_a_label_v;
}

Binding typeScreen_n29_a_label_v {
    expression: "type.listPath";
    dependencies: ["type.listPath"];
}

SlotFill typeScreen_n29_children {
    slot: "children";
    content: [typeScreen_n30];
}

Body typeScreen_n30 {
    form: ui::BodyForm.Repeat;
    repeat: typeScreen_n30_repeat;
}

Repeat typeScreen_n30_repeat {
    collection: typeScreen_n30_of;
    item: "instance";
    key: typeScreen_n31_key;
    body: typeScreen_n31;
}

Binding typeScreen_n30_of {
    expression: "list.data";
    resultType: "List";
    dependencies: ["list.data"];
}

Binding typeScreen_n31_key {
    expression: "instance.name";
    dependencies: ["instance.name"];
}

Body typeScreen_n31 {
    form: ui::BodyForm.Call;
    call: typeScreen_n31_call;
}

Call typeScreen_n31_call {
    component: instanceView;
    arguments: [typeScreen_n31_a_type, typeScreen_n31_a_instance];
}

Argument typeScreen_n31_a_type {
    parameter: "type";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n31_a_type_v;
}

Binding typeScreen_n31_a_type_v {
    expression: "type";
    dependencies: ["type"];
}

Argument typeScreen_n31_a_instance {
    parameter: "instance";
    form: ui::ArgumentForm.Binding;
    value: typeScreen_n31_a_instance_v;
}

Binding typeScreen_n31_a_instance_v {
    expression: "instance";
    dependencies: ["instance"];
}
