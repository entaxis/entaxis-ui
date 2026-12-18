spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Element, Parameter, Repeat, Run, SlotFill, TextRuns}

# The declaration of a service type, read from the model at build time, in a grid of panels, its fields as ruled rows of name and type, its states as chips toned by their names with its transitions in a table closed at first, and its events with their inputs.
typeView : Component {
    symbol = "TypeView"
    parameters = [typeView_p_type]
    body = typeView_n0
}

typeView_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

typeView_n0 : Body {
    form = Call
    call = typeView_n0_call
}

typeView_n0_call : Call {
    component = ui::kit::kitPanelGrid
    arguments = [typeView_n0_a_id]
    slots = [typeView_n0_children]
}

typeView_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "declaration"
}

typeView_n0_children : SlotFill {
    slot = "children"
    content = [typeView_n1, typeView_n14, typeView_n34]
}

typeView_n1 : Body {
    form = Call
    call = typeView_n1_call
}

typeView_n1_call : Call {
    component = ui::kit::kitPanel
    arguments = [typeView_n1_a_id]
    slots = [typeView_n1_children]
}

typeView_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields-panel"
}

typeView_n1_children : SlotFill {
    slot = "children"
    content = [typeView_n2, typeView_n4]
}

typeView_n2 : Body {
    form = Call
    call = typeView_n2_call
}

typeView_n2_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [typeView_n2_a_id]
    slots = [typeView_n2_children]
}

typeView_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

typeView_n2_children : SlotFill {
    slot = "children"
    content = [typeView_n3]
}

typeView_n3 : Body {
    form = Call
    call = typeView_n3_call
}

typeView_n3_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [typeView_n3_a_id, typeView_n3_a_level]
    slots = [typeView_n3_children]
}

typeView_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

typeView_n3_a_level : Argument {
    parameter = "level"
    form = Binding
    value = typeView_n3_a_level_v
}

typeView_n3_a_level_v : Binding {
    expression = "3"
}

typeView_n3_children : SlotFill {
    slot = "children"
    content = [typeView_n3_text]
}

typeView_n3_text : Body {
    form = TextRuns
    runs = typeView_n3_runs
}

typeView_n3_runs : TextRuns {
    runs = [typeView_n3_r0]
}

typeView_n3_r0 : Run {
    form = Literal
    literal = "Fields"
}

typeView_n4 : Body {
    form = Call
    call = typeView_n4_call
}

typeView_n4_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [typeView_n4_a_id, typeView_n4_a_label]
    slots = [typeView_n4_children]
}

typeView_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fields"
}

typeView_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Fields"
}

typeView_n4_children : SlotFill {
    slot = "children"
    content = [typeView_n5]
}

typeView_n5 : Body {
    form = Repeat
    repeat = typeView_n5_repeat
}

typeView_n5_repeat : Repeat {
    collection = typeView_n5_of
    item = "field"
    key = typeView_n6_key
    body = typeView_n6
}

typeView_n5_of : Binding {
    expression = "type.fields"
    resultType = "List"
    dependencies = ["type.fields"]
}

typeView_n6_key : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n6 : Body {
    form = Call
    call = typeView_n6_call
}

typeView_n6_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n6_a_id]
    slots = [typeView_n6_children]
}

typeView_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

typeView_n6_children : SlotFill {
    slot = "children"
    content = [typeView_n7, typeView_n8]
}

typeView_n7 : Body {
    form = Call
    call = typeView_n7_call
}

typeView_n7_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n7_a_id]
    slots = [typeView_n7_children]
}

typeView_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

typeView_n7_children : SlotFill {
    slot = "children"
    content = [typeView_n7_text]
}

typeView_n7_text : Body {
    form = TextRuns
    runs = typeView_n7_runs
}

typeView_n7_runs : TextRuns {
    runs = [typeView_n7_r0]
}

typeView_n7_r0 : Run {
    form = Binding
    binding = typeView_n7_r0_v
}

typeView_n7_r0_v : Binding {
    expression = "field.name"
    dependencies = ["field.name"]
}

typeView_n8 : Body {
    form = Call
    call = typeView_n8_call
}

typeView_n8_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n8_a_id]
    slots = [typeView_n8_children]
}

typeView_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type"
}

typeView_n8_children : SlotFill {
    slot = "children"
    content = [typeView_n9, typeView_n10, typeView_n12]
}

typeView_n9 : Body {
    form = Call
    call = typeView_n9_call
}

typeView_n9_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n9_a_id]
    slots = [typeView_n9_children]
}

typeView_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "type-text"
}

typeView_n9_children : SlotFill {
    slot = "children"
    content = [typeView_n9_text]
}

typeView_n9_text : Body {
    form = TextRuns
    runs = typeView_n9_runs
}

typeView_n9_runs : TextRuns {
    runs = [typeView_n9_r0]
}

typeView_n9_r0 : Run {
    form = Binding
    binding = typeView_n9_r0_v
}

typeView_n9_r0_v : Binding {
    expression = "field.typeText"
    dependencies = ["field.typeText"]
}

typeView_n10 : Body {
    form = Choose
    choose = typeView_n10_choose
}

typeView_n10_choose : Choose {
    predicate = typeView_n10_test
    thenBody = typeView_n11
}

typeView_n10_test : Binding {
    expression = "field.scope"
    resultType = "Bool"
    dependencies = ["field.scope"]
}

typeView_n11 : Body {
    form = Call
    call = typeView_n11_call
}

typeView_n11_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n11_a_id]
    slots = [typeView_n11_children]
}

typeView_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "scope"
}

typeView_n11_children : SlotFill {
    slot = "children"
    content = [typeView_n11_text]
}

typeView_n11_text : Body {
    form = TextRuns
    runs = typeView_n11_runs
}

typeView_n11_runs : TextRuns {
    runs = [typeView_n11_r0]
}

typeView_n11_r0 : Run {
    form = Literal
    literal = "scope"
}

typeView_n12 : Body {
    form = Choose
    choose = typeView_n12_choose
}

typeView_n12_choose : Choose {
    predicate = typeView_n12_test
    thenBody = typeView_n13
}

typeView_n12_test : Binding {
    expression = "field.derived"
    resultType = "Bool"
    dependencies = ["field.derived"]
}

typeView_n13 : Body {
    form = Call
    call = typeView_n13_call
}

typeView_n13_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n13_a_id]
    slots = [typeView_n13_children]
}

typeView_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "derived"
}

typeView_n13_children : SlotFill {
    slot = "children"
    content = [typeView_n13_text]
}

typeView_n13_text : Body {
    form = TextRuns
    runs = typeView_n13_runs
}

typeView_n13_runs : TextRuns {
    runs = [typeView_n13_r0]
}

typeView_n13_r0 : Run {
    form = Literal
    literal = "derived"
}

typeView_n14 : Body {
    form = Choose
    choose = typeView_n14_choose
}

typeView_n14_choose : Choose {
    predicate = typeView_n14_test
    thenBody = typeView_n15
}

typeView_n14_test : Binding {
    expression = "type.stateField != \"\""
    resultType = "Bool"
    dependencies = ["type.stateField"]
}

typeView_n15 : Body {
    form = Call
    call = typeView_n15_call
}

typeView_n15_call : Call {
    component = ui::kit::kitPanel
    arguments = [typeView_n15_a_id]
    slots = [typeView_n15_children]
}

typeView_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "machine"
}

typeView_n15_children : SlotFill {
    slot = "children"
    content = [typeView_n16, typeView_n18, typeView_n21]
}

typeView_n16 : Body {
    form = Call
    call = typeView_n16_call
}

typeView_n16_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [typeView_n16_a_id]
    slots = [typeView_n16_children]
}

typeView_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

typeView_n16_children : SlotFill {
    slot = "children"
    content = [typeView_n17]
}

typeView_n17 : Body {
    form = Call
    call = typeView_n17_call
}

typeView_n17_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [typeView_n17_a_id, typeView_n17_a_level]
    slots = [typeView_n17_children]
}

typeView_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

typeView_n17_a_level : Argument {
    parameter = "level"
    form = Binding
    value = typeView_n17_a_level_v
}

typeView_n17_a_level_v : Binding {
    expression = "3"
}

typeView_n17_children : SlotFill {
    slot = "children"
    content = [typeView_n17_text]
}

typeView_n17_text : Body {
    form = TextRuns
    runs = typeView_n17_runs
}

typeView_n17_runs : TextRuns {
    runs = [typeView_n17_r0]
}

typeView_n17_r0 : Run {
    form = Literal
    literal = "States"
}

typeView_n18 : Body {
    form = Call
    call = typeView_n18_call
}

typeView_n18_call : Call {
    component = ui::kit::kitChipRow
    arguments = [typeView_n18_a_id, typeView_n18_a_label]
    slots = [typeView_n18_children]
}

typeView_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "states"
}

typeView_n18_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "States"
}

typeView_n18_children : SlotFill {
    slot = "children"
    content = [typeView_n19]
}

typeView_n19 : Body {
    form = Repeat
    repeat = typeView_n19_repeat
}

typeView_n19_repeat : Repeat {
    collection = typeView_n19_of
    item = "state"
    key = typeView_n20_key
    body = typeView_n20
}

typeView_n19_of : Binding {
    expression = "type.states"
    resultType = "List"
    dependencies = ["type.states"]
}

typeView_n20_key : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n20 : Body {
    form = Call
    call = typeView_n20_call
}

typeView_n20_call : Call {
    component = ui::kit::kitBadge
    arguments = [typeView_n20_a_id, typeView_n20_a_tone, typeView_n20_a_tones]
    slots = [typeView_n20_children]
}

typeView_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

typeView_n20_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = typeView_n20_a_tone_v
}

typeView_n20_a_tone_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n20_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral"
}

typeView_n20_children : SlotFill {
    slot = "children"
    content = [typeView_n20_text]
}

typeView_n20_text : Body {
    form = TextRuns
    runs = typeView_n20_runs
}

typeView_n20_runs : TextRuns {
    runs = [typeView_n20_r0]
}

typeView_n20_r0 : Run {
    form = Binding
    binding = typeView_n20_r0_v
}

typeView_n20_r0_v : Binding {
    expression = "state"
    dependencies = ["state"]
}

typeView_n21 : Body {
    form = Call
    call = typeView_n21_call
}

typeView_n21_call : Call {
    component = ui::kit::kitDisclosure
    arguments = [typeView_n21_a_id, typeView_n21_a_label]
    slots = [typeView_n21_children]
}

typeView_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transitions-section"
}

typeView_n21_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Transitions"
}

typeView_n21_children : SlotFill {
    slot = "children"
    content = [typeView_n22]
}

typeView_n22 : Body {
    form = Call
    call = typeView_n22_call
}

typeView_n22_call : Call {
    component = ui::kit::kitDataTable
    arguments = [typeView_n22_a_id]
    slots = [typeView_n22_children]
}

typeView_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "transitions"
}

typeView_n22_children : SlotFill {
    slot = "children"
    content = [typeView_n23, typeView_n28]
}

typeView_n23 : Body {
    form = Element
    element = typeView_n23_el
}

typeView_n23_el : Element {
    id = "head"
    kind = TableRow
    children = [typeView_n24, typeView_n25, typeView_n26, typeView_n27]
}

typeView_n24 : Body {
    form = Call
    call = typeView_n24_call
}

typeView_n24_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n24_a_id]
    slots = [typeView_n24_children]
}

typeView_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "from"
}

typeView_n24_children : SlotFill {
    slot = "children"
    content = [typeView_n24_text]
}

typeView_n24_text : Body {
    form = TextRuns
    runs = typeView_n24_runs
}

typeView_n24_runs : TextRuns {
    runs = [typeView_n24_r0]
}

typeView_n24_r0 : Run {
    form = Literal
    literal = "From"
}

typeView_n25 : Body {
    form = Call
    call = typeView_n25_call
}

typeView_n25_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n25_a_id]
    slots = [typeView_n25_children]
}

typeView_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

typeView_n25_children : SlotFill {
    slot = "children"
    content = [typeView_n25_text]
}

typeView_n25_text : Body {
    form = TextRuns
    runs = typeView_n25_runs
}

typeView_n25_runs : TextRuns {
    runs = [typeView_n25_r0]
}

typeView_n25_r0 : Run {
    form = Literal
    literal = "Event"
}

typeView_n26 : Body {
    form = Call
    call = typeView_n26_call
}

typeView_n26_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n26_a_id]
    slots = [typeView_n26_children]
}

typeView_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "to"
}

typeView_n26_children : SlotFill {
    slot = "children"
    content = [typeView_n26_text]
}

typeView_n26_text : Body {
    form = TextRuns
    runs = typeView_n26_runs
}

typeView_n26_runs : TextRuns {
    runs = [typeView_n26_r0]
}

typeView_n26_r0 : Run {
    form = Literal
    literal = "To"
}

typeView_n27 : Body {
    form = Call
    call = typeView_n27_call
}

typeView_n27_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [typeView_n27_a_id]
    slots = [typeView_n27_children]
}

typeView_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

typeView_n27_children : SlotFill {
    slot = "children"
    content = [typeView_n27_text]
}

typeView_n27_text : Body {
    form = TextRuns
    runs = typeView_n27_runs
}

typeView_n27_runs : TextRuns {
    runs = [typeView_n27_r0]
}

typeView_n27_r0 : Run {
    form = Literal
    literal = "Refused"
}

typeView_n28 : Body {
    form = Repeat
    repeat = typeView_n28_repeat
}

typeView_n28_repeat : Repeat {
    collection = typeView_n28_of
    item = "move"
    key = typeView_n29_key
    body = typeView_n29
}

typeView_n28_of : Binding {
    expression = "type.transitions"
    resultType = "List"
    dependencies = ["type.transitions"]
}

typeView_n29_key : Binding {
    expression = "move.index"
    dependencies = ["move.index"]
}

typeView_n29 : Body {
    form = Element
    element = typeView_n29_el
}

typeView_n29_el : Element {
    id = "transition"
    kind = TableRow
    children = [typeView_n30, typeView_n31, typeView_n32, typeView_n33]
}

typeView_n30 : Body {
    form = Call
    call = typeView_n30_call
}

typeView_n30_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n30_a_id]
    slots = [typeView_n30_children]
}

typeView_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "from"
}

typeView_n30_children : SlotFill {
    slot = "children"
    content = [typeView_n30_text]
}

typeView_n30_text : Body {
    form = TextRuns
    runs = typeView_n30_runs
}

typeView_n30_runs : TextRuns {
    runs = [typeView_n30_r0]
}

typeView_n30_r0 : Run {
    form = Binding
    binding = typeView_n30_r0_v
}

typeView_n30_r0_v : Binding {
    expression = "move.from"
    dependencies = ["move.from"]
}

typeView_n31 : Body {
    form = Call
    call = typeView_n31_call
}

typeView_n31_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n31_a_id]
    slots = [typeView_n31_children]
}

typeView_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

typeView_n31_children : SlotFill {
    slot = "children"
    content = [typeView_n31_text]
}

typeView_n31_text : Body {
    form = TextRuns
    runs = typeView_n31_runs
}

typeView_n31_runs : TextRuns {
    runs = [typeView_n31_r0]
}

typeView_n31_r0 : Run {
    form = Binding
    binding = typeView_n31_r0_v
}

typeView_n31_r0_v : Binding {
    expression = "move.event"
    dependencies = ["move.event"]
}

typeView_n32 : Body {
    form = Call
    call = typeView_n32_call
}

typeView_n32_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n32_a_id]
    slots = [typeView_n32_children]
}

typeView_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "to"
}

typeView_n32_children : SlotFill {
    slot = "children"
    content = [typeView_n32_text]
}

typeView_n32_text : Body {
    form = TextRuns
    runs = typeView_n32_runs
}

typeView_n32_runs : TextRuns {
    runs = [typeView_n32_r0]
}

typeView_n32_r0 : Run {
    form = Binding
    binding = typeView_n32_r0_v
}

typeView_n32_r0_v : Binding {
    expression = "move.to"
    dependencies = ["move.to"]
}

typeView_n33 : Body {
    form = Call
    call = typeView_n33_call
}

typeView_n33_call : Call {
    component = ui::kit::kitTableCell
    arguments = [typeView_n33_a_id]
    slots = [typeView_n33_children]
}

typeView_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "refusal"
}

typeView_n33_children : SlotFill {
    slot = "children"
    content = [typeView_n33_text]
}

typeView_n33_text : Body {
    form = TextRuns
    runs = typeView_n33_runs
}

typeView_n33_runs : TextRuns {
    runs = [typeView_n33_r0]
}

typeView_n33_r0 : Run {
    form = Binding
    binding = typeView_n33_r0_v
}

typeView_n33_r0_v : Binding {
    expression = "move.refusal"
    dependencies = ["move.refusal"]
}

typeView_n34 : Body {
    form = Call
    call = typeView_n34_call
}

typeView_n34_call : Call {
    component = ui::kit::kitPanel
    arguments = [typeView_n34_a_id]
    slots = [typeView_n34_children]
}

typeView_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events-panel"
}

typeView_n34_children : SlotFill {
    slot = "children"
    content = [typeView_n35, typeView_n37]
}

typeView_n35 : Body {
    form = Call
    call = typeView_n35_call
}

typeView_n35_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [typeView_n35_a_id]
    slots = [typeView_n35_children]
}

typeView_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

typeView_n35_children : SlotFill {
    slot = "children"
    content = [typeView_n36]
}

typeView_n36 : Body {
    form = Call
    call = typeView_n36_call
}

typeView_n36_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [typeView_n36_a_id, typeView_n36_a_level]
    slots = [typeView_n36_children]
}

typeView_n36_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

typeView_n36_a_level : Argument {
    parameter = "level"
    form = Binding
    value = typeView_n36_a_level_v
}

typeView_n36_a_level_v : Binding {
    expression = "3"
}

typeView_n36_children : SlotFill {
    slot = "children"
    content = [typeView_n36_text]
}

typeView_n36_text : Body {
    form = TextRuns
    runs = typeView_n36_runs
}

typeView_n36_runs : TextRuns {
    runs = [typeView_n36_r0]
}

typeView_n36_r0 : Run {
    form = Literal
    literal = "Events"
}

typeView_n37 : Body {
    form = Call
    call = typeView_n37_call
}

typeView_n37_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [typeView_n37_a_id, typeView_n37_a_label]
    slots = [typeView_n37_children]
}

typeView_n37_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events"
}

typeView_n37_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Events"
}

typeView_n37_children : SlotFill {
    slot = "children"
    content = [typeView_n38]
}

typeView_n38 : Body {
    form = Repeat
    repeat = typeView_n38_repeat
}

typeView_n38_repeat : Repeat {
    collection = typeView_n38_of
    item = "event"
    key = typeView_n39_key
    body = typeView_n39
}

typeView_n38_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

typeView_n39_key : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

typeView_n39 : Body {
    form = Call
    call = typeView_n39_call
}

typeView_n39_call : Call {
    component = ui::kit::kitInline
    arguments = [typeView_n39_a_id]
    slots = [typeView_n39_children]
}

typeView_n39_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "event"
}

typeView_n39_children : SlotFill {
    slot = "children"
    content = [typeView_n40, typeView_n41]
}

typeView_n40 : Body {
    form = Call
    call = typeView_n40_call
}

typeView_n40_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n40_a_id]
    slots = [typeView_n40_children]
}

typeView_n40_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

typeView_n40_children : SlotFill {
    slot = "children"
    content = [typeView_n40_text]
}

typeView_n40_text : Body {
    form = TextRuns
    runs = typeView_n40_runs
}

typeView_n40_runs : TextRuns {
    runs = [typeView_n40_r0]
}

typeView_n40_r0 : Run {
    form = Binding
    binding = typeView_n40_r0_v
}

typeView_n40_r0_v : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

typeView_n41 : Body {
    form = Call
    call = typeView_n41_call
}

typeView_n41_call : Call {
    component = ui::kit::kitChipRow
    arguments = [typeView_n41_a_id, typeView_n41_a_label]
    slots = [typeView_n41_children]
}

typeView_n41_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "inputs"
}

typeView_n41_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Inputs"
}

typeView_n41_children : SlotFill {
    slot = "children"
    content = [typeView_n42]
}

typeView_n42 : Body {
    form = Repeat
    repeat = typeView_n42_repeat
}

typeView_n42_repeat : Repeat {
    collection = typeView_n42_of
    item = "input"
    key = typeView_n43_key
    body = typeView_n43
}

typeView_n42_of : Binding {
    expression = "event.inputs"
    resultType = "List"
    dependencies = ["event.inputs"]
}

typeView_n43_key : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

typeView_n43 : Body {
    form = Call
    call = typeView_n43_call
}

typeView_n43_call : Call {
    component = ui::kit::kitParagraph
    arguments = [typeView_n43_a_id]
    slots = [typeView_n43_children]
}

typeView_n43_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "input"
}

typeView_n43_children : SlotFill {
    slot = "children"
    content = [typeView_n43_text]
}

typeView_n43_text : Body {
    form = TextRuns
    runs = typeView_n43_runs
}

typeView_n43_runs : TextRuns {
    runs = [typeView_n43_r0, typeView_n43_r1, typeView_n43_r2]
}

typeView_n43_r0 : Run {
    form = Binding
    binding = typeView_n43_r0_v
}

typeView_n43_r0_v : Binding {
    expression = "input.name"
    dependencies = ["input.name"]
}

typeView_n43_r1 : Run {
    form = Literal
    literal = ": "
}

typeView_n43_r2 : Run {
    form = Binding
    binding = typeView_n43_r2_v
}

typeView_n43_r2_v : Binding {
    expression = "input.typeText"
    dependencies = ["input.typeText"]
}
