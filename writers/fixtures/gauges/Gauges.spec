spec 0.3

package gauges;

use ui;

// What a program that Spec serves computes, each gauge with its last value and the readings behind it, the share of each in the sum, and the readings of one gauge by its name; the program answers no shares where it cannot divide.
Component gauges {
    symbol: "Gauges";
    body: gauges_n0;
}

Body gauges_n0 {
    form: ui::BodyForm.Call;
    call: gauges_n0_call;
}

Call gauges_n0_call {
    component: ui::kit::kitStack;
    arguments: [gauges_n0_a_id];
    slots: [gauges_n0_children];
}

Argument gauges_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "gauges";
}

SlotFill gauges_n0_children {
    slot: "children";
    content: [gauges_n1];
}

Body gauges_n1 {
    form: ui::BodyForm.Query;
    query: gauges_n1_query;
}

Query gauges_n1_query {
    source: ::stationRead;
    arguments: [gauges_n1_a_id];
    as: "station";
    body: gauges_n2;
    messages: [gauges_n1_httpMessage, gauges_n1_httpTextMessage, gauges_n1_httpEmptyMessage, gauges_n1_networkMessage, gauges_n1_answerMessage, gauges_n1_inputMessage];
}

Argument gauges_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "meters::station";
}

MessageText gauges_n1_httpMessage {
    code: "http";
    text: gauges_n1_httpMessage_text;
}

TextRuns gauges_n1_httpMessage_text {
    runs: [gauges_n1_httpMessage_text_r0];
}

Run gauges_n1_httpMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {code}: {error}";
}

MessageText gauges_n1_httpTextMessage {
    code: "httpText";
    text: gauges_n1_httpTextMessage_text;
}

TextRuns gauges_n1_httpTextMessage_text {
    runs: [gauges_n1_httpTextMessage_text_r0];
}

Run gauges_n1_httpTextMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}: {text}";
}

MessageText gauges_n1_httpEmptyMessage {
    code: "httpEmpty";
    text: gauges_n1_httpEmptyMessage_text;
}

TextRuns gauges_n1_httpEmptyMessage_text {
    runs: [gauges_n1_httpEmptyMessage_text_r0];
}

Run gauges_n1_httpEmptyMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "HTTP {status}";
}

MessageText gauges_n1_networkMessage {
    code: "network";
    text: gauges_n1_networkMessage_text;
}

TextRuns gauges_n1_networkMessage_text {
    runs: [gauges_n1_networkMessage_text_r0];
}

Run gauges_n1_networkMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "network: {reason}";
}

MessageText gauges_n1_answerMessage {
    code: "answer";
    text: gauges_n1_answerMessage_text;
}

TextRuns gauges_n1_answerMessage_text {
    runs: [gauges_n1_answerMessage_text_r0];
}

Run gauges_n1_answerMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad answer: {detail}";
}

MessageText gauges_n1_inputMessage {
    code: "input";
    text: gauges_n1_inputMessage_text;
}

TextRuns gauges_n1_inputMessage_text {
    runs: [gauges_n1_inputMessage_text_r0];
}

Run gauges_n1_inputMessage_text_r0 {
    form: ui::RunForm.Literal;
    literal: "bad input: {detail}";
}

Body gauges_n2 {
    form: ui::BodyForm.Call;
    call: gauges_n2_call;
}

Call gauges_n2_call {
    component: ui::kit::kitStack;
    arguments: [gauges_n2_a_id];
    slots: [gauges_n2_children];
}

Argument gauges_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "read";
}

SlotFill gauges_n2_children {
    slot: "children";
    content: [gauges_n3, gauges_n9, gauges_n10, gauges_n11, gauges_n19, gauges_n22, gauges_n25];
}

Body gauges_n3 {
    form: ui::BodyForm.Call;
    call: gauges_n3_call;
}

Call gauges_n3_call {
    component: ui::kit::kitKpiRow;
    arguments: [gauges_n3_a_id];
    slots: [gauges_n3_children];
}

Argument gauges_n3_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "figures";
}

SlotFill gauges_n3_children {
    slot: "children";
    content: [gauges_n4];
}

Body gauges_n4 {
    form: ui::BodyForm.Repeat;
    repeat: gauges_n4_repeat;
}

Repeat gauges_n4_repeat {
    collection: gauges_n4_of;
    item: "gauge";
    keyBy: ui::RepeatKey.Index;
    body: gauges_n5;
}

Binding gauges_n4_of {
    expression: "station.data.gauges";
    resultType: "List";
    dependencies: ["station.data.gauges"];
}

Body gauges_n5 {
    form: ui::BodyForm.Call;
    call: gauges_n5_call;
}

Call gauges_n5_call {
    component: ui::kit::kitKpi;
    arguments: [gauges_n5_a_id];
    slots: [gauges_n5_children];
}

Argument gauges_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "gauge";
}

SlotFill gauges_n5_children {
    slot: "children";
    content: [gauges_n6, gauges_n7, gauges_n8];
}

Body gauges_n6 {
    form: ui::BodyForm.Call;
    call: gauges_n6_call;
}

Call gauges_n6_call {
    component: ui::kit::kitKpiValue;
    arguments: [gauges_n6_a_id];
    slots: [gauges_n6_children];
}

Argument gauges_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill gauges_n6_children {
    slot: "children";
    content: [gauges_n6_text];
}

Body gauges_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n6_runs;
}

TextRuns gauges_n6_runs {
    runs: [gauges_n6_r0];
}

Run gauges_n6_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n6_r0_v;
}

Binding gauges_n6_r0_v {
    expression: "gauge.value";
    dependencies: ["gauge.value"];
}

Body gauges_n7 {
    form: ui::BodyForm.Call;
    call: gauges_n7_call;
}

Call gauges_n7_call {
    component: ui::kit::kitKpiLabel;
    arguments: [gauges_n7_a_id];
    slots: [gauges_n7_children];
}

Argument gauges_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "label";
}

SlotFill gauges_n7_children {
    slot: "children";
    content: [gauges_n7_text];
}

Body gauges_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n7_runs;
}

TextRuns gauges_n7_runs {
    runs: [gauges_n7_r0];
}

Run gauges_n7_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n7_r0_v;
}

Binding gauges_n7_r0_v {
    expression: "gauge.name";
    dependencies: ["gauge.name"];
}

Body gauges_n8 {
    form: ui::BodyForm.Call;
    call: gauges_n8_call;
}

Call gauges_n8_call {
    component: ui::kit::kitKpiLine;
    arguments: [gauges_n8_a_id, gauges_n8_a_points];
}

Argument gauges_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

Argument gauges_n8_a_points {
    parameter: "points";
    form: ui::ArgumentForm.Binding;
    value: gauges_n8_a_points_v;
}

Binding gauges_n8_a_points_v {
    expression: "gauge.points";
    dependencies: ["gauge.points"];
}

Body gauges_n9 {
    form: ui::BodyForm.Call;
    call: gauges_n9_call;
}

Call gauges_n9_call {
    component: ui::kit::kitMeter;
    arguments: [gauges_n9_a_id, gauges_n9_a_label, gauges_n9_a_value, gauges_n9_a_min, gauges_n9_a_max];
    slots: [gauges_n9_children];
}

Argument gauges_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "mean";
}

Argument gauges_n9_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Mean";
}

Argument gauges_n9_a_value {
    parameter: "value";
    form: ui::ArgumentForm.Binding;
    value: gauges_n9_a_value_v;
}

Binding gauges_n9_a_value_v {
    expression: "station.data.mean";
    dependencies: ["station.data.mean"];
}

Argument gauges_n9_a_min {
    parameter: "min";
    form: ui::ArgumentForm.Binding;
    value: gauges_n9_a_min_v;
}

Binding gauges_n9_a_min_v {
    expression: "0";
}

Argument gauges_n9_a_max {
    parameter: "max";
    form: ui::ArgumentForm.Binding;
    value: gauges_n9_a_max_v;
}

Binding gauges_n9_a_max_v {
    expression: "10";
}

SlotFill gauges_n9_children {
    slot: "children";
    content: [gauges_n9_text];
}

Body gauges_n9_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n9_runs;
}

TextRuns gauges_n9_runs {
    runs: [gauges_n9_r0, gauges_n9_r1];
}

Run gauges_n9_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n9_r0_v;
}

Binding gauges_n9_r0_v {
    expression: "station.data.mean";
    dependencies: ["station.data.mean"];
}

Run gauges_n9_r1 {
    form: ui::RunForm.Literal;
    literal: " of 10";
}

Body gauges_n10 {
    form: ui::BodyForm.Call;
    call: gauges_n10_call;
}

Call gauges_n10_call {
    component: ui::kit::kitAge;
    arguments: [gauges_n10_a_id, gauges_n10_a_since];
}

Argument gauges_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "age";
}

Argument gauges_n10_a_since {
    parameter: "since";
    form: ui::ArgumentForm.Binding;
    value: gauges_n10_a_since_v;
}

Binding gauges_n10_a_since_v {
    expression: "station.data.begun";
    dependencies: ["station.data.begun"];
}

Body gauges_n11 {
    form: ui::BodyForm.Call;
    call: gauges_n11_call;
}

Call gauges_n11_call {
    component: ui::kit::kitDataTable;
    arguments: [gauges_n11_a_id, gauges_n11_a_emptyMessage];
    slots: [gauges_n11_children];
}

Argument gauges_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "shares";
}

Argument gauges_n11_a_emptyMessage {
    parameter: "emptyMessage";
    form: ui::ArgumentForm.Literal;
    literal: "No gauge yet";
}

SlotFill gauges_n11_children {
    slot: "children";
    content: [gauges_n12, gauges_n15];
}

Body gauges_n12 {
    form: ui::BodyForm.Element;
    element: gauges_n12_el;
}

Element gauges_n12_el {
    id: "head";
    kind: ui::ElementKind.TableRow;
    children: [gauges_n13, gauges_n14];
}

Body gauges_n13 {
    form: ui::BodyForm.Call;
    call: gauges_n13_call;
}

Call gauges_n13_call {
    component: ui::kit::kitSortHeader;
    arguments: [gauges_n13_a_id];
    slots: [gauges_n13_children];
}

Argument gauges_n13_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill gauges_n13_children {
    slot: "children";
    content: [gauges_n13_text];
}

Body gauges_n13_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n13_runs;
}

TextRuns gauges_n13_runs {
    runs: [gauges_n13_r0];
}

Run gauges_n13_r0 {
    form: ui::RunForm.Literal;
    literal: "Gauge";
}

Body gauges_n14 {
    form: ui::BodyForm.Call;
    call: gauges_n14_call;
}

Call gauges_n14_call {
    component: ui::kit::kitSortHeader;
    arguments: [gauges_n14_a_id];
    slots: [gauges_n14_children];
}

Argument gauges_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "percent";
}

SlotFill gauges_n14_children {
    slot: "children";
    content: [gauges_n14_text];
}

Body gauges_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n14_runs;
}

TextRuns gauges_n14_runs {
    runs: [gauges_n14_r0];
}

Run gauges_n14_r0 {
    form: ui::RunForm.Literal;
    literal: "Share";
}

Body gauges_n15 {
    form: ui::BodyForm.Repeat;
    repeat: gauges_n15_repeat;
}

Repeat gauges_n15_repeat {
    collection: gauges_n15_of;
    item: "share";
    keyBy: ui::RepeatKey.Index;
    body: gauges_n16;
}

Binding gauges_n15_of {
    expression: "station.data.shares";
    resultType: "List";
    dependencies: ["station.data.shares"];
}

Body gauges_n16 {
    form: ui::BodyForm.Element;
    element: gauges_n16_el;
}

Element gauges_n16_el {
    id: "share";
    kind: ui::ElementKind.TableRow;
    children: [gauges_n17, gauges_n18];
}

Body gauges_n17 {
    form: ui::BodyForm.Call;
    call: gauges_n17_call;
}

Call gauges_n17_call {
    component: ui::kit::kitTableCell;
    arguments: [gauges_n17_a_id];
    slots: [gauges_n17_children];
}

Argument gauges_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill gauges_n17_children {
    slot: "children";
    content: [gauges_n17_text];
}

Body gauges_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n17_runs;
}

TextRuns gauges_n17_runs {
    runs: [gauges_n17_r0];
}

Run gauges_n17_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n17_r0_v;
}

Binding gauges_n17_r0_v {
    expression: "share.name";
    dependencies: ["share.name"];
}

Body gauges_n18 {
    form: ui::BodyForm.Call;
    call: gauges_n18_call;
}

Call gauges_n18_call {
    component: ui::kit::kitFigureCell;
    arguments: [gauges_n18_a_id, gauges_n18_a_number, gauges_n18_a_unit];
}

Argument gauges_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "percent";
}

Argument gauges_n18_a_number {
    parameter: "number";
    form: ui::ArgumentForm.Binding;
    value: gauges_n18_a_number_v;
}

Binding gauges_n18_a_number_v {
    expression: "share.percent";
    dependencies: ["share.percent"];
}

Argument gauges_n18_a_unit {
    parameter: "unit";
    form: ui::ArgumentForm.Literal;
    literal: "%";
}

Body gauges_n19 {
    form: ui::BodyForm.Call;
    call: gauges_n19_call;
}

Call gauges_n19_call {
    component: ui::kit::kitRankedBars;
    arguments: [gauges_n19_a_id, gauges_n19_a_label];
    slots: [gauges_n19_children];
}

Argument gauges_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "bars";
}

Argument gauges_n19_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Shares, the largest first";
}

SlotFill gauges_n19_children {
    slot: "children";
    content: [gauges_n20];
}

Body gauges_n20 {
    form: ui::BodyForm.Repeat;
    repeat: gauges_n20_repeat;
}

Repeat gauges_n20_repeat {
    collection: gauges_n20_of;
    item: "share";
    keyBy: ui::RepeatKey.Index;
    body: gauges_n21;
}

Binding gauges_n20_of {
    expression: "station.data.shares";
    resultType: "List";
    dependencies: ["station.data.shares"];
}

Body gauges_n21 {
    form: ui::BodyForm.Call;
    call: gauges_n21_call;
}

Call gauges_n21_call {
    component: ui::kit::kitRankedBar;
    arguments: [gauges_n21_a_id, gauges_n21_a_value];
    slots: [gauges_n21_children];
}

Argument gauges_n21_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "bar";
}

Argument gauges_n21_a_value {
    parameter: "value";
    form: ui::ArgumentForm.Binding;
    value: gauges_n21_a_value_v;
}

Binding gauges_n21_a_value_v {
    expression: "share.percent";
    dependencies: ["share.percent"];
}

SlotFill gauges_n21_children {
    slot: "children";
    content: [gauges_n21_text];
}

Body gauges_n21_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n21_runs;
}

TextRuns gauges_n21_runs {
    runs: [gauges_n21_r0];
}

Run gauges_n21_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n21_r0_v;
}

Binding gauges_n21_r0_v {
    expression: "share.name";
    dependencies: ["share.name"];
}

Body gauges_n22 {
    form: ui::BodyForm.Call;
    call: gauges_n22_call;
}

Call gauges_n22_call {
    component: ui::kit::kitRingChart;
    arguments: [gauges_n22_a_id, gauges_n22_a_label];
    slots: [gauges_n22_children];
}

Argument gauges_n22_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "ring";
}

Argument gauges_n22_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "percent";
}

SlotFill gauges_n22_children {
    slot: "children";
    content: [gauges_n23];
}

Body gauges_n23 {
    form: ui::BodyForm.Repeat;
    repeat: gauges_n23_repeat;
}

Repeat gauges_n23_repeat {
    collection: gauges_n23_of;
    item: "share";
    keyBy: ui::RepeatKey.Index;
    body: gauges_n24;
}

Binding gauges_n23_of {
    expression: "station.data.shares";
    resultType: "List";
    dependencies: ["station.data.shares"];
}

Body gauges_n24 {
    form: ui::BodyForm.Call;
    call: gauges_n24_call;
}

Call gauges_n24_call {
    component: ui::kit::kitRingSlice;
    arguments: [gauges_n24_a_id, gauges_n24_a_value];
    slots: [gauges_n24_children];
}

Argument gauges_n24_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "slice";
}

Argument gauges_n24_a_value {
    parameter: "value";
    form: ui::ArgumentForm.Binding;
    value: gauges_n24_a_value_v;
}

Binding gauges_n24_a_value_v {
    expression: "share.percent";
    dependencies: ["share.percent"];
}

SlotFill gauges_n24_children {
    slot: "children";
    content: [gauges_n24_text];
}

Body gauges_n24_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n24_runs;
}

TextRuns gauges_n24_runs {
    runs: [gauges_n24_r0];
}

Run gauges_n24_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n24_r0_v;
}

Binding gauges_n24_r0_v {
    expression: "share.name";
    dependencies: ["share.name"];
}

Body gauges_n25 {
    form: ui::BodyForm.Call;
    call: gauges_n25_call;
}

Call gauges_n25_call {
    component: ui::kit::kitKpiRow;
    arguments: [gauges_n25_a_id];
    slots: [gauges_n25_children];
}

Argument gauges_n25_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "entry";
}

SlotFill gauges_n25_children {
    slot: "children";
    content: [gauges_n26];
}

Body gauges_n26 {
    form: ui::BodyForm.Call;
    call: gauges_n26_call;
}

Call gauges_n26_call {
    component: ui::kit::kitKpi;
    arguments: [gauges_n26_a_id];
    slots: [gauges_n26_children];
}

Argument gauges_n26_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "north";
}

SlotFill gauges_n26_children {
    slot: "children";
    content: [gauges_n27, gauges_n28, gauges_n29];
}

Body gauges_n27 {
    form: ui::BodyForm.Call;
    call: gauges_n27_call;
}

Call gauges_n27_call {
    component: ui::kit::kitKpiValue;
    arguments: [gauges_n27_a_id];
    slots: [gauges_n27_children];
}

Argument gauges_n27_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "value";
}

SlotFill gauges_n27_children {
    slot: "children";
    content: [gauges_n27_text];
}

Body gauges_n27_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n27_runs;
}

TextRuns gauges_n27_runs {
    runs: [gauges_n27_r0];
}

Run gauges_n27_r0 {
    form: ui::RunForm.Binding;
    binding: gauges_n27_r0_v;
}

Binding gauges_n27_r0_v {
    expression: "count(station.data.readings.north)";
    dependencies: ["station.data.readings.north"];
}

Body gauges_n28 {
    form: ui::BodyForm.Call;
    call: gauges_n28_call;
}

Call gauges_n28_call {
    component: ui::kit::kitKpiLabel;
    arguments: [gauges_n28_a_id];
    slots: [gauges_n28_children];
}

Argument gauges_n28_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "label";
}

SlotFill gauges_n28_children {
    slot: "children";
    content: [gauges_n28_text];
}

Body gauges_n28_text {
    form: ui::BodyForm.TextRuns;
    runs: gauges_n28_runs;
}

TextRuns gauges_n28_runs {
    runs: [gauges_n28_r0, gauges_n28_r1];
}

Run gauges_n28_r0 {
    form: ui::RunForm.Literal;
    literal: "readings of north, one gauge of ";
}

Run gauges_n28_r1 {
    form: ui::RunForm.Binding;
    binding: gauges_n28_r1_v;
}

Binding gauges_n28_r1_v {
    expression: "count(station.data.readings)";
    dependencies: ["station.data.readings"];
}

Body gauges_n29 {
    form: ui::BodyForm.Call;
    call: gauges_n29_call;
}

Call gauges_n29_call {
    component: ui::kit::kitKpiLine;
    arguments: [gauges_n29_a_id, gauges_n29_a_points];
}

Argument gauges_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "line";
}

Argument gauges_n29_a_points {
    parameter: "points";
    form: ui::ArgumentForm.Binding;
    value: gauges_n29_a_points_v;
}

Binding gauges_n29_a_points_v {
    expression: "station.data.readings.north";
    dependencies: ["station.data.readings.north"];
}
