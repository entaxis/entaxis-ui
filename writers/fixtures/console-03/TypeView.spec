spec 0.3

package ui::console;

use ui;

// The declaration of a service type, read from the model at build time, as a grid of panels of its fields as ruled rows of name and type and of its events with their inputs, then a panel of its states across the whole width, as chips toned by their names, its machine drawn as a graph of its states and moves without marks, and its transitions in a table closed at first.
Component typeView {
    symbol: "TypeView";
    parameters: [typeView_p_type];
    body: typeView_n0;
}

Parameter typeView_p_type {
    name: "type";
    valueType: "ui::ServiceType";
}

Body typeView_n0 {
    form: ui::BodyForm.Call;
    call: typeView_n0_call;
}

Call typeView_n0_call {
    component: ui::kit::kitStack;
    arguments: [typeView_n0_a_id];
    slots: [typeView_n0_children];
}

Argument typeView_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "declaration";
}

SlotFill typeView_n0_children {
    slot: "children";
    content: [typeView_n1, typeView_n25];
}

Body typeView_n1 {
    form: ui::BodyForm.Call;
    call: typeView_n1_call;
}

Call typeView_n1_call {
    component: ui::kit::kitPanelGrid;
    arguments: [typeView_n1_a_id];
    slots: [typeView_n1_children];
}

Argument typeView_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "panels";
}

SlotFill typeView_n1_children {
    slot: "children";
    content: [typeView_n2, typeView_n15];
}

Body typeView_n2 {
    form: ui::BodyForm.Call;
    call: typeView_n2_call;
}

Call typeView_n2_call {
    component: ui::kit::kitPanel;
    arguments: [typeView_n2_a_id];
    slots: [typeView_n2_children];
}

Argument typeView_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "fields-panel";
}

SlotFill typeView_n2_children {
    slot: "children";
    content: [typeView_n3, typeView_n5];
}

Body typeView_n3 {
    form: ui::BodyForm.Call;
    call: typeView_n3_call;
}

Call typeView_n3_call {
    component: ui::kit::kitPanelHeader;
    arguments: [typeView_n3_a_id];
    slots: [typeView_n3_children];
}

Argument typeView_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill typeView_n3_children {
    slot: "children";
    content: [typeView_n4];
}

Body typeView_n4 {
    form: ui::BodyForm.Call;
    call: typeView_n4_call;
}

Call typeView_n4_call {
    component: ui::kit::kitSectionHeading;
    arguments: [typeView_n4_a_id, typeView_n4_a_level];
    slots: [typeView_n4_children];
}

Argument typeView_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

Argument typeView_n4_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: typeView_n4_a_level_v;
}

Binding typeView_n4_a_level_v {
    expression: "3";
}

SlotFill typeView_n4_children {
    slot: "children";
    content: [typeView_n4_text];
}

Body typeView_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n4_runs;
}

TextRuns typeView_n4_runs {
    runs: [typeView_n4_r0];
}

Run typeView_n4_r0 {
    form: ui::RunForm.Literal;
    literal: "Fields";
}

Body typeView_n5 {
    form: ui::BodyForm.Call;
    call: typeView_n5_call;
}

Call typeView_n5_call {
    component: ui::kit::kitFieldTable;
    arguments: [typeView_n5_a_id, typeView_n5_a_label];
    slots: [typeView_n5_children];
}

Argument typeView_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "fields";
}

Argument typeView_n5_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Fields";
}

SlotFill typeView_n5_children {
    slot: "children";
    content: [typeView_n6];
}

Body typeView_n6 {
    form: ui::BodyForm.Repeat;
    repeat: typeView_n6_repeat;
}

Repeat typeView_n6_repeat {
    collection: typeView_n6_of;
    item: "field";
    key: typeView_n7_key;
    body: typeView_n7;
}

Binding typeView_n6_of {
    expression: "type.fields";
    resultType: "List";
    dependencies: ["type.fields"];
}

Binding typeView_n7_key {
    expression: "field.name";
    dependencies: ["field.name"];
}

Body typeView_n7 {
    form: ui::BodyForm.Call;
    call: typeView_n7_call;
}

Call typeView_n7_call {
    component: ui::kit::kitInline;
    arguments: [typeView_n7_a_id];
    slots: [typeView_n7_children];
}

Argument typeView_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "field";
}

SlotFill typeView_n7_children {
    slot: "children";
    content: [typeView_n8, typeView_n9];
}

Body typeView_n8 {
    form: ui::BodyForm.Call;
    call: typeView_n8_call;
}

Call typeView_n8_call {
    component: ui::kit::kitParagraph;
    arguments: [typeView_n8_a_id];
    slots: [typeView_n8_children];
}

Argument typeView_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill typeView_n8_children {
    slot: "children";
    content: [typeView_n8_text];
}

Body typeView_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n8_runs;
}

TextRuns typeView_n8_runs {
    runs: [typeView_n8_r0];
}

Run typeView_n8_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n8_r0_v;
}

Binding typeView_n8_r0_v {
    expression: "field.name";
    dependencies: ["field.name"];
}

Body typeView_n9 {
    form: ui::BodyForm.Call;
    call: typeView_n9_call;
}

Call typeView_n9_call {
    component: ui::kit::kitInline;
    arguments: [typeView_n9_a_id];
    slots: [typeView_n9_children];
}

Argument typeView_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "type";
}

SlotFill typeView_n9_children {
    slot: "children";
    content: [typeView_n10, typeView_n11, typeView_n13];
}

Body typeView_n10 {
    form: ui::BodyForm.Call;
    call: typeView_n10_call;
}

Call typeView_n10_call {
    component: ui::kit::kitParagraph;
    arguments: [typeView_n10_a_id];
    slots: [typeView_n10_children];
}

Argument typeView_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "type-text";
}

SlotFill typeView_n10_children {
    slot: "children";
    content: [typeView_n10_text];
}

Body typeView_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n10_runs;
}

TextRuns typeView_n10_runs {
    runs: [typeView_n10_r0];
}

Run typeView_n10_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n10_r0_v;
}

Binding typeView_n10_r0_v {
    expression: "field.typeText";
    dependencies: ["field.typeText"];
}

Body typeView_n11 {
    form: ui::BodyForm.Choose;
    choose: typeView_n11_choose;
}

Choose typeView_n11_choose {
    predicate: typeView_n11_test;
    thenBody: typeView_n12;
}

Binding typeView_n11_test {
    expression: "field.scope";
    resultType: "Bool";
    dependencies: ["field.scope"];
}

Body typeView_n12 {
    form: ui::BodyForm.Call;
    call: typeView_n12_call;
}

Call typeView_n12_call {
    component: ui::kit::kitBadge;
    arguments: [typeView_n12_a_id];
    slots: [typeView_n12_children];
}

Argument typeView_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "scope";
}

SlotFill typeView_n12_children {
    slot: "children";
    content: [typeView_n12_text];
}

Body typeView_n12_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n12_runs;
}

TextRuns typeView_n12_runs {
    runs: [typeView_n12_r0];
}

Run typeView_n12_r0 {
    form: ui::RunForm.Literal;
    literal: "scope";
}

Body typeView_n13 {
    form: ui::BodyForm.Choose;
    choose: typeView_n13_choose;
}

Choose typeView_n13_choose {
    predicate: typeView_n13_test;
    thenBody: typeView_n14;
}

Binding typeView_n13_test {
    expression: "field.derived";
    resultType: "Bool";
    dependencies: ["field.derived"];
}

Body typeView_n14 {
    form: ui::BodyForm.Call;
    call: typeView_n14_call;
}

Call typeView_n14_call {
    component: ui::kit::kitBadge;
    arguments: [typeView_n14_a_id];
    slots: [typeView_n14_children];
}

Argument typeView_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "derived";
}

SlotFill typeView_n14_children {
    slot: "children";
    content: [typeView_n14_text];
}

Body typeView_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n14_runs;
}

TextRuns typeView_n14_runs {
    runs: [typeView_n14_r0];
}

Run typeView_n14_r0 {
    form: ui::RunForm.Literal;
    literal: "derived";
}

Body typeView_n15 {
    form: ui::BodyForm.Call;
    call: typeView_n15_call;
}

Call typeView_n15_call {
    component: ui::kit::kitPanel;
    arguments: [typeView_n15_a_id];
    slots: [typeView_n15_children];
}

Argument typeView_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "events-panel";
}

SlotFill typeView_n15_children {
    slot: "children";
    content: [typeView_n16, typeView_n18];
}

Body typeView_n16 {
    form: ui::BodyForm.Call;
    call: typeView_n16_call;
}

Call typeView_n16_call {
    component: ui::kit::kitPanelHeader;
    arguments: [typeView_n16_a_id];
    slots: [typeView_n16_children];
}

Argument typeView_n16_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill typeView_n16_children {
    slot: "children";
    content: [typeView_n17];
}

Body typeView_n17 {
    form: ui::BodyForm.Call;
    call: typeView_n17_call;
}

Call typeView_n17_call {
    component: ui::kit::kitSectionHeading;
    arguments: [typeView_n17_a_id, typeView_n17_a_level];
    slots: [typeView_n17_children];
}

Argument typeView_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

Argument typeView_n17_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: typeView_n17_a_level_v;
}

Binding typeView_n17_a_level_v {
    expression: "3";
}

SlotFill typeView_n17_children {
    slot: "children";
    content: [typeView_n17_text];
}

Body typeView_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n17_runs;
}

TextRuns typeView_n17_runs {
    runs: [typeView_n17_r0];
}

Run typeView_n17_r0 {
    form: ui::RunForm.Literal;
    literal: "Events";
}

Body typeView_n18 {
    form: ui::BodyForm.Call;
    call: typeView_n18_call;
}

Call typeView_n18_call {
    component: ui::kit::kitFieldTable;
    arguments: [typeView_n18_a_id, typeView_n18_a_label];
    slots: [typeView_n18_children];
}

Argument typeView_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "events";
}

Argument typeView_n18_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Events";
}

SlotFill typeView_n18_children {
    slot: "children";
    content: [typeView_n19];
}

Body typeView_n19 {
    form: ui::BodyForm.Repeat;
    repeat: typeView_n19_repeat;
}

Repeat typeView_n19_repeat {
    collection: typeView_n19_of;
    item: "event";
    key: typeView_n20_key;
    body: typeView_n20;
}

Binding typeView_n19_of {
    expression: "type.events";
    resultType: "List";
    dependencies: ["type.events"];
}

Binding typeView_n20_key {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body typeView_n20 {
    form: ui::BodyForm.Call;
    call: typeView_n20_call;
}

Call typeView_n20_call {
    component: ui::kit::kitInline;
    arguments: [typeView_n20_a_id];
    slots: [typeView_n20_children];
}

Argument typeView_n20_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "event";
}

SlotFill typeView_n20_children {
    slot: "children";
    content: [typeView_n21, typeView_n22];
}

Body typeView_n21 {
    form: ui::BodyForm.Call;
    call: typeView_n21_call;
}

Call typeView_n21_call {
    component: ui::kit::kitParagraph;
    arguments: [typeView_n21_a_id];
    slots: [typeView_n21_children];
}

Argument typeView_n21_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill typeView_n21_children {
    slot: "children";
    content: [typeView_n21_text];
}

Body typeView_n21_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n21_runs;
}

TextRuns typeView_n21_runs {
    runs: [typeView_n21_r0];
}

Run typeView_n21_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n21_r0_v;
}

Binding typeView_n21_r0_v {
    expression: "event.name";
    dependencies: ["event.name"];
}

Body typeView_n22 {
    form: ui::BodyForm.Call;
    call: typeView_n22_call;
}

Call typeView_n22_call {
    component: ui::kit::kitChipRow;
    arguments: [typeView_n22_a_id, typeView_n22_a_label];
    slots: [typeView_n22_children];
}

Argument typeView_n22_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "inputs";
}

Argument typeView_n22_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Inputs";
}

SlotFill typeView_n22_children {
    slot: "children";
    content: [typeView_n23];
}

Body typeView_n23 {
    form: ui::BodyForm.Repeat;
    repeat: typeView_n23_repeat;
}

Repeat typeView_n23_repeat {
    collection: typeView_n23_of;
    item: "input";
    key: typeView_n24_key;
    body: typeView_n24;
}

Binding typeView_n23_of {
    expression: "event.inputs";
    resultType: "List";
    dependencies: ["event.inputs"];
}

Binding typeView_n24_key {
    expression: "input.name";
    dependencies: ["input.name"];
}

Body typeView_n24 {
    form: ui::BodyForm.Call;
    call: typeView_n24_call;
}

Call typeView_n24_call {
    component: ui::kit::kitParagraph;
    arguments: [typeView_n24_a_id];
    slots: [typeView_n24_children];
}

Argument typeView_n24_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "input";
}

SlotFill typeView_n24_children {
    slot: "children";
    content: [typeView_n24_text];
}

Body typeView_n24_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n24_runs;
}

TextRuns typeView_n24_runs {
    runs: [typeView_n24_r0, typeView_n24_r1, typeView_n24_r2];
}

Run typeView_n24_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n24_r0_v;
}

Binding typeView_n24_r0_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Run typeView_n24_r1 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run typeView_n24_r2 {
    form: ui::RunForm.Binding;
    binding: typeView_n24_r2_v;
}

Binding typeView_n24_r2_v {
    expression: "input.typeText";
    dependencies: ["input.typeText"];
}

Body typeView_n25 {
    form: ui::BodyForm.Choose;
    choose: typeView_n25_choose;
}

Choose typeView_n25_choose {
    predicate: typeView_n25_test;
    thenBody: typeView_n26;
}

Binding typeView_n25_test {
    expression: "type.stateField != \"\"";
    resultType: "Bool";
    dependencies: ["type.stateField"];
}

Body typeView_n26 {
    form: ui::BodyForm.Call;
    call: typeView_n26_call;
}

Call typeView_n26_call {
    component: ui::kit::kitPanel;
    arguments: [typeView_n26_a_id];
    slots: [typeView_n26_children];
}

Argument typeView_n26_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "machine";
}

SlotFill typeView_n26_children {
    slot: "children";
    content: [typeView_n27, typeView_n29, typeView_n32, typeView_n33];
}

Body typeView_n27 {
    form: ui::BodyForm.Call;
    call: typeView_n27_call;
}

Call typeView_n27_call {
    component: ui::kit::kitPanelHeader;
    arguments: [typeView_n27_a_id];
    slots: [typeView_n27_children];
}

Argument typeView_n27_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill typeView_n27_children {
    slot: "children";
    content: [typeView_n28];
}

Body typeView_n28 {
    form: ui::BodyForm.Call;
    call: typeView_n28_call;
}

Call typeView_n28_call {
    component: ui::kit::kitSectionHeading;
    arguments: [typeView_n28_a_id, typeView_n28_a_level];
    slots: [typeView_n28_children];
}

Argument typeView_n28_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

Argument typeView_n28_a_level {
    parameter: "level";
    form: ui::ArgumentForm.Binding;
    value: typeView_n28_a_level_v;
}

Binding typeView_n28_a_level_v {
    expression: "3";
}

SlotFill typeView_n28_children {
    slot: "children";
    content: [typeView_n28_text];
}

Body typeView_n28_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n28_runs;
}

TextRuns typeView_n28_runs {
    runs: [typeView_n28_r0];
}

Run typeView_n28_r0 {
    form: ui::RunForm.Literal;
    literal: "States";
}

Body typeView_n29 {
    form: ui::BodyForm.Call;
    call: typeView_n29_call;
}

Call typeView_n29_call {
    component: ui::kit::kitChipRow;
    arguments: [typeView_n29_a_id, typeView_n29_a_label];
    slots: [typeView_n29_children];
}

Argument typeView_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "states";
}

Argument typeView_n29_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "States";
}

SlotFill typeView_n29_children {
    slot: "children";
    content: [typeView_n30];
}

Body typeView_n30 {
    form: ui::BodyForm.Repeat;
    repeat: typeView_n30_repeat;
}

Repeat typeView_n30_repeat {
    collection: typeView_n30_of;
    item: "state";
    key: typeView_n31_key;
    body: typeView_n31;
}

Binding typeView_n30_of {
    expression: "type.states";
    resultType: "List";
    dependencies: ["type.states"];
}

Binding typeView_n31_key {
    expression: "state";
    dependencies: ["state"];
}

Body typeView_n31 {
    form: ui::BodyForm.Call;
    call: typeView_n31_call;
}

Call typeView_n31_call {
    component: ui::kit::kitBadge;
    arguments: [typeView_n31_a_id, typeView_n31_a_tone, typeView_n31_a_tones];
    slots: [typeView_n31_children];
}

Argument typeView_n31_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "state";
}

Argument typeView_n31_a_tone {
    parameter: "tone";
    form: ui::ArgumentForm.Binding;
    value: typeView_n31_a_tone_v;
}

Binding typeView_n31_a_tone_v {
    expression: "state";
    dependencies: ["state"];
}

Argument typeView_n31_a_tones {
    parameter: "tones";
    form: ui::ArgumentForm.Literal;
    literal: "Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral";
}

SlotFill typeView_n31_children {
    slot: "children";
    content: [typeView_n31_text];
}

Body typeView_n31_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n31_runs;
}

TextRuns typeView_n31_runs {
    runs: [typeView_n31_r0];
}

Run typeView_n31_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n31_r0_v;
}

Binding typeView_n31_r0_v {
    expression: "state";
    dependencies: ["state"];
}

Body typeView_n32 {
    form: ui::BodyForm.Call;
    call: typeView_n32_call;
}

Call typeView_n32_call {
    component: ui::kit::kitMachineGraph;
    arguments: [typeView_n32_a_id, typeView_n32_a_label, typeView_n32_a_graph];
}

Argument typeView_n32_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "graph";
}

Argument typeView_n32_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: typeView_n32_a_label_v;
}

Binding typeView_n32_a_label_v {
    expression: "type.name";
    dependencies: ["type.name"];
}

Argument typeView_n32_a_graph {
    parameter: "graph";
    form: ui::ArgumentForm.Binding;
    value: typeView_n32_a_graph_v;
}

Binding typeView_n32_a_graph_v {
    expression: "type.moves";
    dependencies: ["type.moves"];
}

Body typeView_n33 {
    form: ui::BodyForm.Call;
    call: typeView_n33_call;
}

Call typeView_n33_call {
    component: ui::kit::kitDisclosure;
    arguments: [typeView_n33_a_id, typeView_n33_a_label];
    slots: [typeView_n33_children];
}

Argument typeView_n33_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "transitions-section";
}

Argument typeView_n33_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Transitions";
}

SlotFill typeView_n33_children {
    slot: "children";
    content: [typeView_n34];
}

Body typeView_n34 {
    form: ui::BodyForm.Call;
    call: typeView_n34_call;
}

Call typeView_n34_call {
    component: ui::kit::kitDataTable;
    arguments: [typeView_n34_a_id];
    slots: [typeView_n34_children];
}

Argument typeView_n34_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "transitions";
}

SlotFill typeView_n34_children {
    slot: "children";
    content: [typeView_n35, typeView_n40];
}

Body typeView_n35 {
    form: ui::BodyForm.Element;
    element: typeView_n35_el;
}

Element typeView_n35_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [typeView_n36, typeView_n37, typeView_n38, typeView_n39];
}

Body typeView_n36 {
    form: ui::BodyForm.Call;
    call: typeView_n36_call;
}

Call typeView_n36_call {
    component: ui::kit::kitTableHeader;
    arguments: [typeView_n36_a_id];
    slots: [typeView_n36_children];
}

Argument typeView_n36_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "from";
}

SlotFill typeView_n36_children {
    slot: "children";
    content: [typeView_n36_text];
}

Body typeView_n36_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n36_runs;
}

TextRuns typeView_n36_runs {
    runs: [typeView_n36_r0];
}

Run typeView_n36_r0 {
    form: ui::RunForm.Literal;
    literal: "From";
}

Body typeView_n37 {
    form: ui::BodyForm.Call;
    call: typeView_n37_call;
}

Call typeView_n37_call {
    component: ui::kit::kitTableHeader;
    arguments: [typeView_n37_a_id];
    slots: [typeView_n37_children];
}

Argument typeView_n37_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "event";
}

SlotFill typeView_n37_children {
    slot: "children";
    content: [typeView_n37_text];
}

Body typeView_n37_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n37_runs;
}

TextRuns typeView_n37_runs {
    runs: [typeView_n37_r0];
}

Run typeView_n37_r0 {
    form: ui::RunForm.Literal;
    literal: "Event";
}

Body typeView_n38 {
    form: ui::BodyForm.Call;
    call: typeView_n38_call;
}

Call typeView_n38_call {
    component: ui::kit::kitTableHeader;
    arguments: [typeView_n38_a_id];
    slots: [typeView_n38_children];
}

Argument typeView_n38_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "to";
}

SlotFill typeView_n38_children {
    slot: "children";
    content: [typeView_n38_text];
}

Body typeView_n38_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n38_runs;
}

TextRuns typeView_n38_runs {
    runs: [typeView_n38_r0];
}

Run typeView_n38_r0 {
    form: ui::RunForm.Literal;
    literal: "To";
}

Body typeView_n39 {
    form: ui::BodyForm.Call;
    call: typeView_n39_call;
}

Call typeView_n39_call {
    component: ui::kit::kitTableHeader;
    arguments: [typeView_n39_a_id];
    slots: [typeView_n39_children];
}

Argument typeView_n39_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill typeView_n39_children {
    slot: "children";
    content: [typeView_n39_text];
}

Body typeView_n39_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n39_runs;
}

TextRuns typeView_n39_runs {
    runs: [typeView_n39_r0];
}

Run typeView_n39_r0 {
    form: ui::RunForm.Literal;
    literal: "Refused";
}

Body typeView_n40 {
    form: ui::BodyForm.Repeat;
    repeat: typeView_n40_repeat;
}

Repeat typeView_n40_repeat {
    collection: typeView_n40_of;
    item: "move";
    key: typeView_n41_key;
    body: typeView_n41;
}

Binding typeView_n40_of {
    expression: "type.transitions";
    resultType: "List";
    dependencies: ["type.transitions"];
}

Binding typeView_n41_key {
    expression: "move.index";
    dependencies: ["move.index"];
}

Body typeView_n41 {
    form: ui::BodyForm.Element;
    element: typeView_n41_el;
}

Element typeView_n41_el {
    id: "transition";
    kind: ui::ElementKind.TableRow;
    children: [typeView_n42, typeView_n43, typeView_n44, typeView_n45];
}

Body typeView_n42 {
    form: ui::BodyForm.Call;
    call: typeView_n42_call;
}

Call typeView_n42_call {
    component: ui::kit::kitTableCell;
    arguments: [typeView_n42_a_id];
    slots: [typeView_n42_children];
}

Argument typeView_n42_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "from";
}

SlotFill typeView_n42_children {
    slot: "children";
    content: [typeView_n42_text];
}

Body typeView_n42_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n42_runs;
}

TextRuns typeView_n42_runs {
    runs: [typeView_n42_r0];
}

Run typeView_n42_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n42_r0_v;
}

Binding typeView_n42_r0_v {
    expression: "move.from";
    dependencies: ["move.from"];
}

Body typeView_n43 {
    form: ui::BodyForm.Call;
    call: typeView_n43_call;
}

Call typeView_n43_call {
    component: ui::kit::kitTableCell;
    arguments: [typeView_n43_a_id];
    slots: [typeView_n43_children];
}

Argument typeView_n43_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "event";
}

SlotFill typeView_n43_children {
    slot: "children";
    content: [typeView_n43_text];
}

Body typeView_n43_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n43_runs;
}

TextRuns typeView_n43_runs {
    runs: [typeView_n43_r0];
}

Run typeView_n43_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n43_r0_v;
}

Binding typeView_n43_r0_v {
    expression: "move.event";
    dependencies: ["move.event"];
}

Body typeView_n44 {
    form: ui::BodyForm.Call;
    call: typeView_n44_call;
}

Call typeView_n44_call {
    component: ui::kit::kitTableCell;
    arguments: [typeView_n44_a_id];
    slots: [typeView_n44_children];
}

Argument typeView_n44_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "to";
}

SlotFill typeView_n44_children {
    slot: "children";
    content: [typeView_n44_text];
}

Body typeView_n44_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n44_runs;
}

TextRuns typeView_n44_runs {
    runs: [typeView_n44_r0];
}

Run typeView_n44_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n44_r0_v;
}

Binding typeView_n44_r0_v {
    expression: "move.to";
    dependencies: ["move.to"];
}

Body typeView_n45 {
    form: ui::BodyForm.Call;
    call: typeView_n45_call;
}

Call typeView_n45_call {
    component: ui::kit::kitTableCell;
    arguments: [typeView_n45_a_id];
    slots: [typeView_n45_children];
}

Argument typeView_n45_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "refusal";
}

SlotFill typeView_n45_children {
    slot: "children";
    content: [typeView_n45_text];
}

Body typeView_n45_text {
    form: ui::BodyForm.TextRuns;
    runs: typeView_n45_runs;
}

TextRuns typeView_n45_runs {
    runs: [typeView_n45_r0];
}

Run typeView_n45_r0 {
    form: ui::RunForm.Binding;
    binding: typeView_n45_r0_v;
}

Binding typeView_n45_r0_v {
    expression: "move.refusal";
    dependencies: ["move.refusal"];
}
