spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# One instance as a compact card, its name and its state, toned by its name, in its head, every field value or the run error of a field in error by its name, a list as one chip per item, a flag as a chip and an empty text as a muted note, and one disclosure per event that opens its form.
instanceView : Component {
    symbol = "InstanceView"
    parameters = [instanceView_p_type, instanceView_p_instance]
    body = instanceView_n0
}

instanceView_p_type : Parameter {
    name = "type"
    valueType = "ui::ServiceType"
}

instanceView_p_instance : Parameter {
    name = "instance"
    valueType = "ui::ServiceInstance"
}

instanceView_n0 : Body {
    form = Call
    call = instanceView_n0_call
}

instanceView_n0_call : Call {
    component = ui::kit::kitCard
    arguments = [instanceView_n0_a_id]
    slots = [instanceView_n0_children]
}

instanceView_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "instance"
}

instanceView_n0_children : SlotFill {
    slot = "children"
    content = [instanceView_n1, instanceView_n5, instanceView_n21]
}

instanceView_n1 : Body {
    form = Call
    call = instanceView_n1_call
}

instanceView_n1_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [instanceView_n1_a_id]
    slots = [instanceView_n1_children]
}

instanceView_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

instanceView_n1_children : SlotFill {
    slot = "children"
    content = [instanceView_n2, instanceView_n3]
}

instanceView_n2 : Body {
    form = Call
    call = instanceView_n2_call
}

instanceView_n2_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [instanceView_n2_a_id, instanceView_n2_a_level]
    slots = [instanceView_n2_children]
}

instanceView_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "id"
}

instanceView_n2_a_level : Argument {
    parameter = "level"
    form = Binding
    value = instanceView_n2_a_level_v
}

instanceView_n2_a_level_v : Binding {
    expression = "3"
}

instanceView_n2_children : SlotFill {
    slot = "children"
    content = [instanceView_n2_text]
}

instanceView_n2_text : Body {
    form = TextRuns
    runs = instanceView_n2_runs
}

instanceView_n2_runs : TextRuns {
    runs = [instanceView_n2_r0]
}

instanceView_n2_r0 : Run {
    form = Binding
    binding = instanceView_n2_r0_v
}

instanceView_n2_r0_v : Binding {
    expression = "instance.name"
    dependencies = ["instance.name"]
}

instanceView_n3 : Body {
    form = Choose
    choose = instanceView_n3_choose
}

instanceView_n3_choose : Choose {
    predicate = instanceView_n3_test
    thenBody = instanceView_n4
}

instanceView_n3_test : Binding {
    expression = "instance.state != \"\""
    resultType = "Bool"
    dependencies = ["instance.state"]
}

instanceView_n4 : Body {
    form = Call
    call = instanceView_n4_call
}

instanceView_n4_call : Call {
    component = ui::kit::kitBadge
    arguments = [instanceView_n4_a_id, instanceView_n4_a_tone, instanceView_n4_a_tones]
    slots = [instanceView_n4_children]
}

instanceView_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

instanceView_n4_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = instanceView_n4_a_tone_v
}

instanceView_n4_a_tone_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}

instanceView_n4_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral"
}

instanceView_n4_children : SlotFill {
    slot = "children"
    content = [instanceView_n4_text]
}

instanceView_n4_text : Body {
    form = TextRuns
    runs = instanceView_n4_runs
}

instanceView_n4_runs : TextRuns {
    runs = [instanceView_n4_r0]
}

instanceView_n4_r0 : Run {
    form = Binding
    binding = instanceView_n4_r0_v
}

instanceView_n4_r0_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}

instanceView_n5 : Body {
    form = Call
    call = instanceView_n5_call
}

instanceView_n5_call : Call {
    component = ui::kit::kitProperties
    arguments = [instanceView_n5_a_id]
    slots = [instanceView_n5_children]
}

instanceView_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "values"
}

instanceView_n5_children : SlotFill {
    slot = "children"
    content = [instanceView_n6, instanceView_n17]
}

instanceView_n6 : Body {
    form = Repeat
    repeat = instanceView_n6_repeat
}

instanceView_n6_repeat : Repeat {
    collection = instanceView_n6_of
    item = "entry"
    key = instanceView_n7_key
    body = instanceView_n7
}

instanceView_n6_of : Binding {
    expression = "instance.values"
    resultType = "List"
    dependencies = ["instance.values"]
}

instanceView_n7_key : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView_n7 : Body {
    form = Call
    call = instanceView_n7_call
}

instanceView_n7_call : Call {
    component = ui::kit::kitProperty
    arguments = [instanceView_n7_a_id]
    slots = [instanceView_n7_children]
}

instanceView_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

instanceView_n7_children : SlotFill {
    slot = "children"
    content = [instanceView_n8, instanceView_n9]
}

instanceView_n8 : Body {
    form = Call
    call = instanceView_n8_call
}

instanceView_n8_call : Call {
    component = ui::kit::kitPropertyName
    arguments = [instanceView_n8_a_id]
    slots = [instanceView_n8_children]
}

instanceView_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

instanceView_n8_children : SlotFill {
    slot = "children"
    content = [instanceView_n8_text]
}

instanceView_n8_text : Body {
    form = TextRuns
    runs = instanceView_n8_runs
}

instanceView_n8_runs : TextRuns {
    runs = [instanceView_n8_r0]
}

instanceView_n8_r0 : Run {
    form = Binding
    binding = instanceView_n8_r0_v
}

instanceView_n8_r0_v : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView_n9 : Body {
    form = Choose
    choose = instanceView_n9_choose
}

instanceView_n9_choose : Choose {
    predicate = instanceView_n9_test
    thenBody = instanceView_n10
    elseBody = instanceView_n12
}

instanceView_n9_test : Binding {
    expression = "entry.value.kind == \"list\""
    resultType = "Bool"
    dependencies = ["entry.value.kind"]
}

instanceView_n10 : Body {
    form = Repeat
    repeat = instanceView_n10_repeat
}

instanceView_n10_repeat : Repeat {
    collection = instanceView_n10_of
    item = "item"
    keyBy = Index
    body = instanceView_n11
}

instanceView_n10_of : Binding {
    expression = "entry.value.items"
    resultType = "List"
    dependencies = ["entry.value.items"]
}

instanceView_n11 : Body {
    form = Call
    call = instanceView_n11_call
}

instanceView_n11_call : Call {
    component = ui::kit::kitPropertyChip
    arguments = [instanceView_n11_a_id]
    slots = [instanceView_n11_children]
}

instanceView_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "item"
}

instanceView_n11_children : SlotFill {
    slot = "children"
    content = [instanceView_n11_text]
}

instanceView_n11_text : Body {
    form = TextRuns
    runs = instanceView_n11_runs
}

instanceView_n11_runs : TextRuns {
    runs = [instanceView_n11_r0]
}

instanceView_n11_r0 : Run {
    form = Binding
    binding = instanceView_n11_r0_v
}

instanceView_n11_r0_v : Binding {
    expression = "item"
    dependencies = ["item"]
}

instanceView_n12 : Body {
    form = Choose
    choose = instanceView_n12_choose
}

instanceView_n12_choose : Choose {
    predicate = instanceView_n12_test
    thenBody = instanceView_n13
    elseBody = instanceView_n14
}

instanceView_n12_test : Binding {
    expression = "entry.value == \"\""
    resultType = "Bool"
    dependencies = ["entry.value"]
}

instanceView_n13 : Body {
    form = Call
    call = instanceView_n13_call
}

instanceView_n13_call : Call {
    component = ui::kit::kitPropertyNote
    arguments = [instanceView_n13_a_id]
    slots = [instanceView_n13_children]
}

instanceView_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "empty"
}

instanceView_n13_children : SlotFill {
    slot = "children"
    content = [instanceView_n13_text]
}

instanceView_n13_text : Body {
    form = TextRuns
    runs = instanceView_n13_runs
}

instanceView_n13_runs : TextRuns {
    runs = [instanceView_n13_r0]
}

instanceView_n13_r0 : Run {
    form = Literal
    literal = "empty"
}

instanceView_n14 : Body {
    form = Choose
    choose = instanceView_n14_choose
}

instanceView_n14_choose : Choose {
    predicate = instanceView_n14_test
    thenBody = instanceView_n15
    elseBody = instanceView_n16
}

instanceView_n14_test : Binding {
    expression = "entry.value.kind == \"bool\""
    resultType = "Bool"
    dependencies = ["entry.value.kind"]
}

instanceView_n15 : Body {
    form = Call
    call = instanceView_n15_call
}

instanceView_n15_call : Call {
    component = ui::kit::kitPropertyChip
    arguments = [instanceView_n15_a_id]
    slots = [instanceView_n15_children]
}

instanceView_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "flag"
}

instanceView_n15_children : SlotFill {
    slot = "children"
    content = [instanceView_n15_text]
}

instanceView_n15_text : Body {
    form = TextRuns
    runs = instanceView_n15_runs
}

instanceView_n15_runs : TextRuns {
    runs = [instanceView_n15_r0]
}

instanceView_n15_r0 : Run {
    form = Binding
    binding = instanceView_n15_r0_v
}

instanceView_n15_r0_v : Binding {
    expression = "entry.value"
    dependencies = ["entry.value"]
}

instanceView_n16 : Body {
    form = Call
    call = instanceView_n16_call
}

instanceView_n16_call : Call {
    component = ui::kit::kitPropertyValue
    arguments = [instanceView_n16_a_id]
    slots = [instanceView_n16_children]
}

instanceView_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shown"
}

instanceView_n16_children : SlotFill {
    slot = "children"
    content = [instanceView_n16_text]
}

instanceView_n16_text : Body {
    form = TextRuns
    runs = instanceView_n16_runs
}

instanceView_n16_runs : TextRuns {
    runs = [instanceView_n16_r0]
}

instanceView_n16_r0 : Run {
    form = Binding
    binding = instanceView_n16_r0_v
}

instanceView_n16_r0_v : Binding {
    expression = "entry.value"
    dependencies = ["entry.value"]
}

instanceView_n17 : Body {
    form = Repeat
    repeat = instanceView_n17_repeat
}

instanceView_n17_repeat : Repeat {
    collection = instanceView_n17_of
    item = "failure"
    key = instanceView_n18_key
    body = instanceView_n18
}

instanceView_n17_of : Binding {
    expression = "instance.runErrors"
    resultType = "List"
    dependencies = ["instance.runErrors"]
}

instanceView_n18_key : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n18 : Body {
    form = Call
    call = instanceView_n18_call
}

instanceView_n18_call : Call {
    component = ui::kit::kitProperty
    arguments = [instanceView_n18_a_id]
    slots = [instanceView_n18_children]
}

instanceView_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
}

instanceView_n18_children : SlotFill {
    slot = "children"
    content = [instanceView_n19, instanceView_n20]
}

instanceView_n19 : Body {
    form = Call
    call = instanceView_n19_call
}

instanceView_n19_call : Call {
    component = ui::kit::kitPropertyName
    arguments = [instanceView_n19_a_id]
    slots = [instanceView_n19_children]
}

instanceView_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

instanceView_n19_children : SlotFill {
    slot = "children"
    content = [instanceView_n19_text]
}

instanceView_n19_text : Body {
    form = TextRuns
    runs = instanceView_n19_runs
}

instanceView_n19_runs : TextRuns {
    runs = [instanceView_n19_r0]
}

instanceView_n19_r0 : Run {
    form = Binding
    binding = instanceView_n19_r0_v
}

instanceView_n19_r0_v : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n20 : Body {
    form = Call
    call = instanceView_n20_call
}

instanceView_n20_call : Call {
    component = ui::kit::kitPropertyValue
    arguments = [instanceView_n20_a_id]
    slots = [instanceView_n20_children]
}

instanceView_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
}

instanceView_n20_children : SlotFill {
    slot = "children"
    content = [instanceView_n20_text]
}

instanceView_n20_text : Body {
    form = TextRuns
    runs = instanceView_n20_runs
}

instanceView_n20_runs : TextRuns {
    runs = [instanceView_n20_r0, instanceView_n20_r1]
}

instanceView_n20_r0 : Run {
    form = Literal
    literal = "run error "
}

instanceView_n20_r1 : Run {
    form = Binding
    binding = instanceView_n20_r1_v
}

instanceView_n20_r1_v : Binding {
    expression = "failure.runError"
    dependencies = ["failure.runError"]
}

instanceView_n21 : Body {
    form = Call
    call = instanceView_n21_call
}

instanceView_n21_call : Call {
    component = ui::kit::kitActionRow
    arguments = [instanceView_n21_a_id]
    slots = [instanceView_n21_children]
}

instanceView_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events"
}

instanceView_n21_children : SlotFill {
    slot = "children"
    content = [instanceView_n22]
}

instanceView_n22 : Body {
    form = Repeat
    repeat = instanceView_n22_repeat
}

instanceView_n22_repeat : Repeat {
    collection = instanceView_n22_of
    item = "event"
    key = instanceView_n23_key
    body = instanceView_n23
}

instanceView_n22_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

instanceView_n23_key : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

instanceView_n23 : Body {
    form = Call
    call = instanceView_n23_call
}

instanceView_n23_call : Call {
    component = eventForm
    arguments = [instanceView_n23_a_type, instanceView_n23_a_instance, instanceView_n23_a_event]
}

instanceView_n23_a_type : Argument {
    parameter = "type"
    form = Binding
    value = instanceView_n23_a_type_v
}

instanceView_n23_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

instanceView_n23_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = instanceView_n23_a_instance_v
}

instanceView_n23_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

instanceView_n23_a_event : Argument {
    parameter = "event"
    form = Binding
    value = instanceView_n23_a_event_v
}

instanceView_n23_a_event_v : Binding {
    expression = "event"
    dependencies = ["event"]
}
