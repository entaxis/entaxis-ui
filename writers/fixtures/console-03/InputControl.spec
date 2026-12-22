spec 0.3

package ui::console;

use ui;

// One input of an event as the control its type takes, labelled label; a part of an option, a list or a map is labelled by the message valueLabel, itemLabel or keyLabel with the label of the input that holds it.
Component inputControl {
    symbol: "InputControl";
    parameters: [inputControl_p_input, inputControl_p_label, inputControl_p_itemLabel, inputControl_p_keyLabel, inputControl_p_valueLabel];
    body: inputControl_n0;
}

Parameter inputControl_p_input {
    name: "input";
    valueType: "ui::ServiceInput";
}

Parameter inputControl_p_label {
    name: "label";
    valueType: "Text";
}

Parameter inputControl_p_itemLabel {
    name: "itemLabel";
    valueType: "Text";
    default: "{label} item";
}

Parameter inputControl_p_keyLabel {
    name: "keyLabel";
    valueType: "Text";
    default: "{label} key";
}

Parameter inputControl_p_valueLabel {
    name: "valueLabel";
    valueType: "Text";
    default: "{label} value";
}

Body inputControl_n0 {
    form: ui::BodyForm.Call;
    call: inputControl_n0_call;
}

Call inputControl_n0_call {
    component: ui::kit::kitStack;
    arguments: [inputControl_n0_a_id];
    slots: [inputControl_n0_children];
}

Argument inputControl_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "input";
}

SlotFill inputControl_n0_children {
    slot: "children";
    content: [inputControl_n1, inputControl_n3, inputControl_n5, inputControl_n7, inputControl_n9, inputControl_n11, inputControl_n13, inputControl_n17, inputControl_n21, inputControl_n28];
}

Body inputControl_n1 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n1_choose;
}

Choose inputControl_n1_choose {
    predicate: inputControl_n1_test;
    thenBody: inputControl_n2;
}

Binding inputControl_n1_test {
    expression: "input.kind == Text";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n2 {
    form: ui::BodyForm.Call;
    call: inputControl_n2_call;
}

Call inputControl_n2_call {
    component: ui::kit::kitTextField;
    arguments: [inputControl_n2_a_id, inputControl_n2_a_name, inputControl_n2_a_label, inputControl_n2_a_required];
    slots: [inputControl_n2_children];
}

Argument inputControl_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "text";
}

Argument inputControl_n2_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n2_a_name_v;
}

Binding inputControl_n2_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n2_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n2_a_label_v;
}

Binding inputControl_n2_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

Argument inputControl_n2_a_required {
    parameter: "required";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n2_a_required_v;
}

Binding inputControl_n2_a_required_v {
    expression: "false";
}

SlotFill inputControl_n2_children {
    slot: "children";
    content: [inputControl_n2_text];
}

Body inputControl_n2_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n2_runs;
}

TextRuns inputControl_n2_runs {
    runs: [inputControl_n2_r0];
}

Run inputControl_n2_r0 {
    form: ui::RunForm.Literal;
    literal: "Text";
}

Body inputControl_n3 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n3_choose;
}

Choose inputControl_n3_choose {
    predicate: inputControl_n3_test;
    thenBody: inputControl_n4;
}

Binding inputControl_n3_test {
    expression: "input.kind == Natural";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n4 {
    form: ui::BodyForm.Call;
    call: inputControl_n4_call;
}

Call inputControl_n4_call {
    component: ui::kit::kitNaturalField;
    arguments: [inputControl_n4_a_id, inputControl_n4_a_name, inputControl_n4_a_label];
    slots: [inputControl_n4_children];
}

Argument inputControl_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "natural";
}

Argument inputControl_n4_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n4_a_name_v;
}

Binding inputControl_n4_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n4_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n4_a_label_v;
}

Binding inputControl_n4_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n4_children {
    slot: "children";
    content: [inputControl_n4_text];
}

Body inputControl_n4_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n4_runs;
}

TextRuns inputControl_n4_runs {
    runs: [inputControl_n4_r0];
}

Run inputControl_n4_r0 {
    form: ui::RunForm.Literal;
    literal: "A natural number";
}

Body inputControl_n5 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n5_choose;
}

Choose inputControl_n5_choose {
    predicate: inputControl_n5_test;
    thenBody: inputControl_n6;
}

Binding inputControl_n5_test {
    expression: "input.kind == Int";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n6 {
    form: ui::BodyForm.Call;
    call: inputControl_n6_call;
}

Call inputControl_n6_call {
    component: ui::kit::kitIntegerField;
    arguments: [inputControl_n6_a_id, inputControl_n6_a_name, inputControl_n6_a_label];
    slots: [inputControl_n6_children];
}

Argument inputControl_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "integer";
}

Argument inputControl_n6_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n6_a_name_v;
}

Binding inputControl_n6_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n6_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n6_a_label_v;
}

Binding inputControl_n6_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n6_children {
    slot: "children";
    content: [inputControl_n6_text];
}

Body inputControl_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n6_runs;
}

TextRuns inputControl_n6_runs {
    runs: [inputControl_n6_r0];
}

Run inputControl_n6_r0 {
    form: ui::RunForm.Literal;
    literal: "A whole number, such as -12";
}

Body inputControl_n7 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n7_choose;
}

Choose inputControl_n7_choose {
    predicate: inputControl_n7_test;
    thenBody: inputControl_n8;
}

Binding inputControl_n7_test {
    expression: "input.kind == Decimal";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n8 {
    form: ui::BodyForm.Call;
    call: inputControl_n8_call;
}

Call inputControl_n8_call {
    component: ui::kit::kitDecimalField;
    arguments: [inputControl_n8_a_id, inputControl_n8_a_name, inputControl_n8_a_label];
    slots: [inputControl_n8_children];
}

Argument inputControl_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "decimal";
}

Argument inputControl_n8_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n8_a_name_v;
}

Binding inputControl_n8_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n8_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n8_a_label_v;
}

Binding inputControl_n8_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n8_children {
    slot: "children";
    content: [inputControl_n8_text];
}

Body inputControl_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n8_runs;
}

TextRuns inputControl_n8_runs {
    runs: [inputControl_n8_r0];
}

Run inputControl_n8_r0 {
    form: ui::RunForm.Literal;
    literal: "A decimal number, such as 12.5";
}

Body inputControl_n9 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n9_choose;
}

Choose inputControl_n9_choose {
    predicate: inputControl_n9_test;
    thenBody: inputControl_n10;
}

Binding inputControl_n9_test {
    expression: "input.kind == Duration";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n10 {
    form: ui::BodyForm.Call;
    call: inputControl_n10_call;
}

Call inputControl_n10_call {
    component: ui::kit::kitDurationField;
    arguments: [inputControl_n10_a_id, inputControl_n10_a_name, inputControl_n10_a_label];
    slots: [inputControl_n10_children];
}

Argument inputControl_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "duration";
}

Argument inputControl_n10_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n10_a_name_v;
}

Binding inputControl_n10_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n10_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n10_a_label_v;
}

Binding inputControl_n10_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n10_children {
    slot: "children";
    content: [inputControl_n10_text];
}

Body inputControl_n10_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n10_runs;
}

TextRuns inputControl_n10_runs {
    runs: [inputControl_n10_r0];
}

Run inputControl_n10_r0 {
    form: ui::RunForm.Literal;
    literal: "A duration with its unit ms, s, m or h, such as 90m";
}

Body inputControl_n11 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n11_choose;
}

Choose inputControl_n11_choose {
    predicate: inputControl_n11_test;
    thenBody: inputControl_n12;
}

Binding inputControl_n11_test {
    expression: "input.kind == Bool";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n12 {
    form: ui::BodyForm.Call;
    call: inputControl_n12_call;
}

Call inputControl_n12_call {
    component: ui::kit::kitCheckbox;
    arguments: [inputControl_n12_a_id, inputControl_n12_a_name];
    slots: [inputControl_n12_children];
}

Argument inputControl_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "bool";
}

Argument inputControl_n12_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n12_a_name_v;
}

Binding inputControl_n12_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

SlotFill inputControl_n12_children {
    slot: "children";
    content: [inputControl_n12_text];
}

Body inputControl_n12_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n12_runs;
}

TextRuns inputControl_n12_runs {
    runs: [inputControl_n12_r0];
}

Run inputControl_n12_r0 {
    form: ui::RunForm.Binding;
    binding: inputControl_n12_r0_v;
}

Binding inputControl_n12_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body inputControl_n13 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n13_choose;
}

Choose inputControl_n13_choose {
    predicate: inputControl_n13_test;
    thenBody: inputControl_n14;
}

Binding inputControl_n13_test {
    expression: "input.kind == Optional";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n14 {
    form: ui::BodyForm.Call;
    call: inputControl_n14_call;
}

Call inputControl_n14_call {
    component: ui::kit::kitOptionalField;
    arguments: [inputControl_n14_a_id, inputControl_n14_a_name, inputControl_n14_a_label];
    slots: [inputControl_n14_children];
}

Argument inputControl_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "optional";
}

Argument inputControl_n14_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n14_a_name_v;
}

Binding inputControl_n14_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n14_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n14_a_label_v;
}

Binding inputControl_n14_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n14_children {
    slot: "children";
    content: [inputControl_n15];
}

Body inputControl_n15 {
    form: ui::BodyForm.Repeat;
    repeat: inputControl_n15_repeat;
}

Repeat inputControl_n15_repeat {
    collection: inputControl_n15_of;
    item: "part";
    key: inputControl_n16_key;
    body: inputControl_n16;
}

Binding inputControl_n15_of {
    expression: "input.parts";
    resultType: "List";
    dependencies: ["input.parts"];
}

Binding inputControl_n16_key {
    expression: "part.name";
    dependencies: ["part.name"];
}

Body inputControl_n16 {
    form: ui::BodyForm.Call;
    call: inputControl_n16_call;
}

Call inputControl_n16_call {
    component: inputControl;
    arguments: [inputControl_n16_a_input, inputControl_n16_a_label];
}

Argument inputControl_n16_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n16_a_input_v;
}

Binding inputControl_n16_a_input_v {
    expression: "part";
    dependencies: ["part"];
}

Argument inputControl_n16_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Message;
    message: inputControl_n16_a_label_message;
}

Message inputControl_n16_a_label_message {
    key: "valueLabel";
    arguments: [inputControl_n16_a_label_message_label];
}

Argument inputControl_n16_a_label_message_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n16_a_label_message_label_v;
}

Binding inputControl_n16_a_label_message_label_v {
    expression: "label";
    dependencies: ["label"];
}

Body inputControl_n17 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n17_choose;
}

Choose inputControl_n17_choose {
    predicate: inputControl_n17_test;
    thenBody: inputControl_n18;
}

Binding inputControl_n17_test {
    expression: "input.kind == List";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n18 {
    form: ui::BodyForm.Call;
    call: inputControl_n18_call;
}

Call inputControl_n18_call {
    component: ui::kit::kitListField;
    arguments: [inputControl_n18_a_id, inputControl_n18_a_name, inputControl_n18_a_label];
    slots: [inputControl_n18_children];
}

Argument inputControl_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "list";
}

Argument inputControl_n18_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n18_a_name_v;
}

Binding inputControl_n18_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n18_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n18_a_label_v;
}

Binding inputControl_n18_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n18_children {
    slot: "children";
    content: [inputControl_n19];
}

Body inputControl_n19 {
    form: ui::BodyForm.Repeat;
    repeat: inputControl_n19_repeat;
}

Repeat inputControl_n19_repeat {
    collection: inputControl_n19_of;
    item: "part";
    key: inputControl_n20_key;
    body: inputControl_n20;
}

Binding inputControl_n19_of {
    expression: "input.parts";
    resultType: "List";
    dependencies: ["input.parts"];
}

Binding inputControl_n20_key {
    expression: "part.name";
    dependencies: ["part.name"];
}

Body inputControl_n20 {
    form: ui::BodyForm.Call;
    call: inputControl_n20_call;
}

Call inputControl_n20_call {
    component: inputControl;
    arguments: [inputControl_n20_a_input, inputControl_n20_a_label];
}

Argument inputControl_n20_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n20_a_input_v;
}

Binding inputControl_n20_a_input_v {
    expression: "part";
    dependencies: ["part"];
}

Argument inputControl_n20_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Message;
    message: inputControl_n20_a_label_message;
}

Message inputControl_n20_a_label_message {
    key: "itemLabel";
    arguments: [inputControl_n20_a_label_message_label];
}

Argument inputControl_n20_a_label_message_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n20_a_label_message_label_v;
}

Binding inputControl_n20_a_label_message_label_v {
    expression: "label";
    dependencies: ["label"];
}

Body inputControl_n21 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n21_choose;
}

Choose inputControl_n21_choose {
    predicate: inputControl_n21_test;
    thenBody: inputControl_n22;
}

Binding inputControl_n21_test {
    expression: "input.kind == Map";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n22 {
    form: ui::BodyForm.Call;
    call: inputControl_n22_call;
}

Call inputControl_n22_call {
    component: ui::kit::kitMapField;
    arguments: [inputControl_n22_a_id, inputControl_n22_a_name, inputControl_n22_a_label];
    slots: [inputControl_n22_children];
}

Argument inputControl_n22_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "map";
}

Argument inputControl_n22_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n22_a_name_v;
}

Binding inputControl_n22_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n22_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n22_a_label_v;
}

Binding inputControl_n22_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

SlotFill inputControl_n22_children {
    slot: "children";
    content: [inputControl_n23];
}

Body inputControl_n23 {
    form: ui::BodyForm.Repeat;
    repeat: inputControl_n23_repeat;
}

Repeat inputControl_n23_repeat {
    collection: inputControl_n23_of;
    item: "part";
    key: inputControl_n24_key;
    body: inputControl_n24;
}

Binding inputControl_n23_of {
    expression: "input.parts";
    resultType: "List";
    dependencies: ["input.parts"];
}

Binding inputControl_n24_key {
    expression: "part.name";
    dependencies: ["part.name"];
}

Body inputControl_n24 {
    form: ui::BodyForm.Call;
    call: inputControl_n24_call;
}

Call inputControl_n24_call {
    component: ui::kit::kitStack;
    arguments: [inputControl_n24_a_id];
    slots: [inputControl_n24_children];
}

Argument inputControl_n24_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "part";
}

SlotFill inputControl_n24_children {
    slot: "children";
    content: [inputControl_n25];
}

Body inputControl_n25 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n25_choose;
}

Choose inputControl_n25_choose {
    predicate: inputControl_n25_test;
    thenBody: inputControl_n26;
    elseBody: inputControl_n27;
}

Binding inputControl_n25_test {
    expression: "part.name == \"key\"";
    resultType: "Bool";
    dependencies: ["part.name"];
}

Body inputControl_n26 {
    form: ui::BodyForm.Call;
    call: inputControl_n26_call;
}

Call inputControl_n26_call {
    component: inputControl;
    arguments: [inputControl_n26_a_input, inputControl_n26_a_label];
}

Argument inputControl_n26_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n26_a_input_v;
}

Binding inputControl_n26_a_input_v {
    expression: "part";
    dependencies: ["part"];
}

Argument inputControl_n26_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Message;
    message: inputControl_n26_a_label_message;
}

Message inputControl_n26_a_label_message {
    key: "keyLabel";
    arguments: [inputControl_n26_a_label_message_label];
}

Argument inputControl_n26_a_label_message_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n26_a_label_message_label_v;
}

Binding inputControl_n26_a_label_message_label_v {
    expression: "label";
    dependencies: ["label"];
}

Body inputControl_n27 {
    form: ui::BodyForm.Call;
    call: inputControl_n27_call;
}

Call inputControl_n27_call {
    component: inputControl;
    arguments: [inputControl_n27_a_input, inputControl_n27_a_label];
}

Argument inputControl_n27_a_input {
    parameter: "input";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n27_a_input_v;
}

Binding inputControl_n27_a_input_v {
    expression: "part";
    dependencies: ["part"];
}

Argument inputControl_n27_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Message;
    message: inputControl_n27_a_label_message;
}

Message inputControl_n27_a_label_message {
    key: "valueLabel";
    arguments: [inputControl_n27_a_label_message_label];
}

Argument inputControl_n27_a_label_message_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n27_a_label_message_label_v;
}

Binding inputControl_n27_a_label_message_label_v {
    expression: "label";
    dependencies: ["label"];
}

Body inputControl_n28 {
    form: ui::BodyForm.Choose;
    choose: inputControl_n28_choose;
}

Choose inputControl_n28_choose {
    predicate: inputControl_n28_test;
    thenBody: inputControl_n29;
}

Binding inputControl_n28_test {
    expression: "input.kind == Member";
    resultType: "Bool";
    dependencies: ["input.kind"];
}

Body inputControl_n29 {
    form: ui::BodyForm.Call;
    call: inputControl_n29_call;
}

Call inputControl_n29_call {
    component: ui::kit::kitChoice;
    arguments: [inputControl_n29_a_id, inputControl_n29_a_name, inputControl_n29_a_label, inputControl_n29_a_closedSet];
    slots: [inputControl_n29_children];
}

Argument inputControl_n29_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "member";
}

Argument inputControl_n29_a_name {
    parameter: "name";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n29_a_name_v;
}

Binding inputControl_n29_a_name_v {
    expression: "input.name";
    dependencies: ["input.name"];
}

Argument inputControl_n29_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n29_a_label_v;
}

Binding inputControl_n29_a_label_v {
    expression: "label";
    dependencies: ["label"];
}

Argument inputControl_n29_a_closedSet {
    parameter: "closedSet";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n29_a_closedSet_v;
}

Binding inputControl_n29_a_closedSet_v {
    expression: "input.closedSet";
    dependencies: ["input.closedSet"];
}

SlotFill inputControl_n29_children {
    slot: "children";
    content: [inputControl_n30];
}

Body inputControl_n30 {
    form: ui::BodyForm.Repeat;
    repeat: inputControl_n30_repeat;
}

Repeat inputControl_n30_repeat {
    collection: inputControl_n30_of;
    item: "member";
    key: inputControl_n31_key;
    body: inputControl_n31;
}

Binding inputControl_n30_of {
    expression: "input.members";
    resultType: "List";
    dependencies: ["input.members"];
}

Binding inputControl_n31_key {
    expression: "member";
    dependencies: ["member"];
}

Body inputControl_n31 {
    form: ui::BodyForm.Call;
    call: inputControl_n31_call;
}

Call inputControl_n31_call {
    component: ui::kit::kitOption;
    arguments: [inputControl_n31_a_id, inputControl_n31_a_value];
    slots: [inputControl_n31_children];
}

Argument inputControl_n31_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "option";
}

Argument inputControl_n31_a_value {
    parameter: "value";
    form: ui::ArgumentForm.Binding;
    value: inputControl_n31_a_value_v;
}

Binding inputControl_n31_a_value_v {
    expression: "member";
    dependencies: ["member"];
}

SlotFill inputControl_n31_children {
    slot: "children";
    content: [inputControl_n31_text];
}

Body inputControl_n31_text {
    form: ui::BodyForm.TextRuns;
    runs: inputControl_n31_runs;
}

TextRuns inputControl_n31_runs {
    runs: [inputControl_n31_r0];
}

Run inputControl_n31_r0 {
    form: ui::RunForm.Binding;
    binding: inputControl_n31_r0_v;
}

Binding inputControl_n31_r0_v {
    expression: "member";
    dependencies: ["member"];
}
