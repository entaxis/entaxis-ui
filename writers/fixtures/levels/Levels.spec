spec 0.3

package levels;

use ui;

// The levels of a kettle as its model declares them - a list of the levels, for each its values with their sources, what it rolls up, what it derives again, the scenarios it keeps and the way down to it; and the small kettle, a variant of the top, whose changed values cite another source.
Component levels {
    symbol: "Levels";
    parameters: [levels_p_levels, levels_p_travel];
    body: levels_n0;
}

Parameter levels_p_levels {
    name: "levels";
    valueType: "List<ui::Level>";
}

Parameter levels_p_travel {
    name: "travel";
    valueType: "ui::System";
}

Body levels_n0 {
    form: ui::BodyForm.Call;
    call: levels_n0_call;
}

Call levels_n0_call {
    component: ui::kit::kitStack;
    arguments: [levels_n0_a_id];
    slots: [levels_n0_children];
}

Argument levels_n0_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "levels";
}

SlotFill levels_n0_children {
    slot: "children";
    content: [levels_n1, levels_n2, levels_n3, levels_n18, levels_n19, levels_n20];
}

Body levels_n1 {
    form: ui::BodyForm.Call;
    call: levels_n1_call;
}

Call levels_n1_call {
    component: ui::kit::kitHeading;
    arguments: [levels_n1_a_id];
    slots: [levels_n1_children];
}

Argument levels_n1_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "title";
}

SlotFill levels_n1_children {
    slot: "children";
    content: [levels_n1_text];
}

Body levels_n1_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n1_runs;
}

TextRuns levels_n1_runs {
    runs: [levels_n1_r0];
}

Run levels_n1_r0 {
    form: ui::RunForm.Literal;
    literal: "The levels of a kettle";
}

Body levels_n2 {
    form: ui::BodyForm.Call;
    call: levels_n2_call;
}

Call levels_n2_call {
    component: ui::kit::kitLevelList;
    arguments: [levels_n2_a_id, levels_n2_a_levels];
}

Argument levels_n2_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "list";
}

Argument levels_n2_a_levels {
    parameter: "levels";
    form: ui::ArgumentForm.Binding;
    value: levels_n2_a_levels_v;
}

Binding levels_n2_a_levels_v {
    expression: "levels";
    dependencies: ["levels"];
}

Body levels_n3 {
    form: ui::BodyForm.Repeat;
    repeat: levels_n3_repeat;
}

Repeat levels_n3_repeat {
    collection: levels_n3_of;
    item: "l";
    key: levels_key_e;
    body: levels_n4;
}

Binding levels_n3_of {
    expression: "levels";
    resultType: "List";
    dependencies: ["levels"];
}

Binding levels_key_e {
    expression: "l.key";
    dependencies: ["l.key"];
}

Body levels_n4 {
    form: ui::BodyForm.Call;
    call: levels_n4_call;
}

Call levels_n4_call {
    component: ui::kit::kitPanel;
    arguments: [levels_n4_a_id];
    slots: [levels_n4_children];
}

Argument levels_n4_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "panel";
}

SlotFill levels_n4_children {
    slot: "children";
    content: [levels_n5, levels_n7, levels_n8, levels_n9, levels_n10, levels_n11, levels_n12, levels_n15];
}

Body levels_n5 {
    form: ui::BodyForm.Call;
    call: levels_n5_call;
}

Call levels_n5_call {
    component: ui::kit::kitPanelHeader;
    arguments: [levels_n5_a_id];
    slots: [levels_n5_children];
}

Argument levels_n5_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "head";
}

SlotFill levels_n5_children {
    slot: "children";
    content: [levels_n6];
}

Body levels_n6 {
    form: ui::BodyForm.Call;
    call: levels_n6_call;
}

Call levels_n6_call {
    component: ui::kit::kitSubheading;
    arguments: [levels_n6_a_id];
    slots: [levels_n6_children];
}

Argument levels_n6_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "name";
}

SlotFill levels_n6_children {
    slot: "children";
    content: [levels_n6_text];
}

Body levels_n6_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n6_runs;
}

TextRuns levels_n6_runs {
    runs: [levels_n6_r0];
}

Run levels_n6_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n6_r0_v;
}

Binding levels_n6_r0_v {
    expression: "l.system.name";
    dependencies: ["l.system.name"];
}

Body levels_n7 {
    form: ui::BodyForm.Call;
    call: levels_n7_call;
}

Call levels_n7_call {
    component: ui::kit::kitParagraph;
    arguments: [levels_n7_a_id];
    slots: [levels_n7_children];
}

Argument levels_n7_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "summary";
}

SlotFill levels_n7_children {
    slot: "children";
    content: [levels_n7_text];
}

Body levels_n7_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n7_runs;
}

TextRuns levels_n7_runs {
    runs: [levels_n7_r0];
}

Run levels_n7_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n7_r0_v;
}

Binding levels_n7_r0_v {
    expression: "l.system.summary";
    dependencies: ["l.system.summary"];
}

Body levels_n8 {
    form: ui::BodyForm.Call;
    call: levels_n8_call;
}

Call levels_n8_call {
    component: ui::kit::kitParagraph;
    arguments: [levels_n8_a_id];
    slots: [levels_n8_children];
}

Argument levels_n8_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "cited";
}

SlotFill levels_n8_children {
    slot: "children";
    content: [levels_n8_text];
}

Body levels_n8_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n8_runs;
}

TextRuns levels_n8_runs {
    runs: [levels_n8_r0, levels_n8_r1, levels_n8_r2, levels_n8_r3, levels_n8_r4];
}

Run levels_n8_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n8_r0_v;
}

Binding levels_n8_r0_v {
    expression: "l.fidelity.cited";
    dependencies: ["l.fidelity.cited"];
}

Run levels_n8_r1 {
    form: ui::RunForm.Literal;
    literal: " of ";
}

Run levels_n8_r2 {
    form: ui::RunForm.Binding;
    binding: levels_n8_r2_v;
}

Binding levels_n8_r2_v {
    expression: "l.fidelity.params";
    dependencies: ["l.fidelity.params"];
}

Run levels_n8_r3 {
    form: ui::RunForm.Literal;
    literal: " numbers name a source, ";
}

Run levels_n8_r4 {
    form: ui::RunForm.Binding;
    binding: levels_n8_r4_v;
}

Binding levels_n8_r4_v {
    expression: "l.fidelity.citedShare.text";
    dependencies: ["l.fidelity.citedShare.text"];
}

Body levels_n9 {
    form: ui::BodyForm.Call;
    call: levels_n9_call;
}

Call levels_n9_call {
    component: ui::kit::kitDeclaredTable;
    arguments: [levels_n9_a_id, levels_n9_a_label, levels_n9_a_parameters];
}

Argument levels_n9_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "values";
}

Argument levels_n9_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Values";
}

Argument levels_n9_a_parameters {
    parameter: "parameters";
    form: ui::ArgumentForm.Binding;
    value: levels_n9_a_parameters_v;
}

Binding levels_n9_a_parameters_v {
    expression: "l.system.parameters";
    dependencies: ["l.system.parameters"];
}

Body levels_n10 {
    form: ui::BodyForm.Call;
    call: levels_n10_call;
}

Call levels_n10_call {
    component: ui::kit::kitRollUpTable;
    arguments: [levels_n10_a_id, levels_n10_a_label, levels_n10_a_quantities];
}

Argument levels_n10_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "rollUp";
}

Argument levels_n10_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Rolled up";
}

Argument levels_n10_a_quantities {
    parameter: "quantities";
    form: ui::ArgumentForm.Binding;
    value: levels_n10_a_quantities_v;
}

Binding levels_n10_a_quantities_v {
    expression: "l.rollUp";
    dependencies: ["l.rollUp"];
}

Body levels_n11 {
    form: ui::BodyForm.Call;
    call: levels_n11_call;
}

Call levels_n11_call {
    component: ui::kit::kitDerivedTable;
    arguments: [levels_n11_a_id, levels_n11_a_label, levels_n11_a_quantities];
}

Argument levels_n11_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "derived";
}

Argument levels_n11_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "Derived again";
}

Argument levels_n11_a_quantities {
    parameter: "quantities";
    form: ui::ArgumentForm.Binding;
    value: levels_n11_a_quantities_v;
}

Binding levels_n11_a_quantities_v {
    expression: "l.abstracts";
    dependencies: ["l.abstracts"];
}

Body levels_n12 {
    form: ui::BodyForm.Call;
    call: levels_n12_call;
}

Call levels_n12_call {
    component: ui::kit::kitBulletList;
    arguments: [levels_n12_a_id];
    slots: [levels_n12_children];
}

Argument levels_n12_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "kept";
}

SlotFill levels_n12_children {
    slot: "children";
    content: [levels_n13];
}

Body levels_n13 {
    form: ui::BodyForm.Repeat;
    repeat: levels_n13_repeat;
}

Repeat levels_n13_repeat {
    collection: levels_n13_of;
    item: "k";
    keyBy: ui::RepeatKey.Index;
    body: levels_n14;
}

Binding levels_n13_of {
    expression: "l.kept";
    resultType: "List";
    dependencies: ["l.kept"];
}

Body levels_n14 {
    form: ui::BodyForm.Call;
    call: levels_n14_call;
}

Call levels_n14_call {
    component: ui::kit::kitItem;
    arguments: [levels_n14_a_id];
    slots: [levels_n14_children];
}

Argument levels_n14_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "scenario";
}

SlotFill levels_n14_children {
    slot: "children";
    content: [levels_n14_text];
}

Body levels_n14_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n14_runs;
}

TextRuns levels_n14_runs {
    runs: [levels_n14_r0];
}

Run levels_n14_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n14_r0_v;
}

Binding levels_n14_r0_v {
    expression: "k";
    dependencies: ["k"];
}

Body levels_n15 {
    form: ui::BodyForm.Call;
    call: levels_n15_call;
}

Call levels_n15_call {
    component: ui::kit::kitNumberedList;
    arguments: [levels_n15_a_id];
    slots: [levels_n15_children];
}

Argument levels_n15_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "chain";
}

SlotFill levels_n15_children {
    slot: "children";
    content: [levels_n16];
}

Body levels_n16 {
    form: ui::BodyForm.Repeat;
    repeat: levels_n16_repeat;
}

Repeat levels_n16_repeat {
    collection: levels_n16_of;
    item: "s";
    key: levels_key_r;
    body: levels_n17;
}

Binding levels_n16_of {
    expression: "l.chain";
    resultType: "List";
    dependencies: ["l.chain"];
}

Binding levels_key_r {
    expression: "s.name";
    dependencies: ["s.name"];
}

Body levels_n17 {
    form: ui::BodyForm.Call;
    call: levels_n17_call;
}

Call levels_n17_call {
    component: ui::kit::kitItem;
    arguments: [levels_n17_a_id];
    slots: [levels_n17_children];
}

Argument levels_n17_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "step";
}

SlotFill levels_n17_children {
    slot: "children";
    content: [levels_n17_text];
}

Body levels_n17_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n17_runs;
}

TextRuns levels_n17_runs {
    runs: [levels_n17_r0, levels_n17_r1, levels_n17_r2];
}

Run levels_n17_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n17_r0_v;
}

Binding levels_n17_r0_v {
    expression: "s.name";
    dependencies: ["s.name"];
}

Run levels_n17_r1 {
    form: ui::RunForm.Literal;
    literal: ": ";
}

Run levels_n17_r2 {
    form: ui::RunForm.Binding;
    binding: levels_n17_r2_v;
}

Binding levels_n17_r2_v {
    expression: "s.detail";
    dependencies: ["s.detail"];
}

Body levels_n18 {
    form: ui::BodyForm.Call;
    call: levels_n18_call;
}

Call levels_n18_call {
    component: ui::kit::kitSubheading;
    arguments: [levels_n18_a_id];
    slots: [levels_n18_children];
}

Argument levels_n18_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "variant";
}

SlotFill levels_n18_children {
    slot: "children";
    content: [levels_n18_text];
}

Body levels_n18_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n18_runs;
}

TextRuns levels_n18_runs {
    runs: [levels_n18_r0, levels_n18_r1, levels_n18_r2];
}

Run levels_n18_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n18_r0_v;
}

Binding levels_n18_r0_v {
    expression: "travel.name";
    dependencies: ["travel.name"];
}

Run levels_n18_r1 {
    form: ui::RunForm.Literal;
    literal: ", ";
}

Run levels_n18_r2 {
    form: ui::RunForm.Binding;
    binding: levels_n18_r2_v;
}

Binding levels_n18_r2_v {
    expression: "travel.variant";
    dependencies: ["travel.variant"];
}

Body levels_n19 {
    form: ui::BodyForm.Call;
    call: levels_n19_call;
}

Call levels_n19_call {
    component: ui::kit::kitParagraph;
    arguments: [levels_n19_a_id];
    slots: [levels_n19_children];
}

Argument levels_n19_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "difference";
}

SlotFill levels_n19_children {
    slot: "children";
    content: [levels_n19_text];
}

Body levels_n19_text {
    form: ui::BodyForm.TextRuns;
    runs: levels_n19_runs;
}

TextRuns levels_n19_runs {
    runs: [levels_n19_r0];
}

Run levels_n19_r0 {
    form: ui::RunForm.Binding;
    binding: levels_n19_r0_v;
}

Binding levels_n19_r0_v {
    expression: "travel.summary";
    dependencies: ["travel.summary"];
}

Body levels_n20 {
    form: ui::BodyForm.Call;
    call: levels_n20_call;
}

Call levels_n20_call {
    component: ui::kit::kitDeclaredTable;
    arguments: [levels_n20_a_id, levels_n20_a_label, levels_n20_a_parameters];
}

Argument levels_n20_a_id {
    parameter: "id";
    form: ui::ArgumentForm.Literal;
    literal: "small";
}

Argument levels_n20_a_label {
    parameter: "label";
    form: ui::ArgumentForm.Literal;
    literal: "The small kettle";
}

Argument levels_n20_a_parameters {
    parameter: "parameters";
    form: ui::ArgumentForm.Binding;
    value: levels_n20_a_parameters_v;
}

Binding levels_n20_a_parameters_v {
    expression: "travel.parameters";
    dependencies: ["travel.parameters"];
}
