spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Choose, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# One instance as a compact card, its name and state in its head, every field value or the run error of a field in error by its name, and one disclosure per event that opens its form.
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
    content = [instanceView_n1, instanceView_n5, instanceView_n14]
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
    arguments = [instanceView_n4_a_id]
    slots = [instanceView_n4_children]
}

instanceView_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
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
    content = [instanceView_n6, instanceView_n10]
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
    form = Call
    call = instanceView_n9_call
}

instanceView_n9_call : Call {
    component = ui::kit::kitPropertyValue
    arguments = [instanceView_n9_a_id]
    slots = [instanceView_n9_children]
}

instanceView_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shown"
}

instanceView_n9_children : SlotFill {
    slot = "children"
    content = [instanceView_n9_text]
}

instanceView_n9_text : Body {
    form = TextRuns
    runs = instanceView_n9_runs
}

instanceView_n9_runs : TextRuns {
    runs = [instanceView_n9_r0]
}

instanceView_n9_r0 : Run {
    form = Binding
    binding = instanceView_n9_r0_v
}

instanceView_n9_r0_v : Binding {
    expression = "entry.value"
    dependencies = ["entry.value"]
}

instanceView_n10 : Body {
    form = Repeat
    repeat = instanceView_n10_repeat
}

instanceView_n10_repeat : Repeat {
    collection = instanceView_n10_of
    item = "failure"
    key = instanceView_n11_key
    body = instanceView_n11
}

instanceView_n10_of : Binding {
    expression = "instance.runErrors"
    resultType = "List"
    dependencies = ["instance.runErrors"]
}

instanceView_n11_key : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n11 : Body {
    form = Call
    call = instanceView_n11_call
}

instanceView_n11_call : Call {
    component = ui::kit::kitProperty
    arguments = [instanceView_n11_a_id]
    slots = [instanceView_n11_children]
}

instanceView_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
}

instanceView_n11_children : SlotFill {
    slot = "children"
    content = [instanceView_n12, instanceView_n13]
}

instanceView_n12 : Body {
    form = Call
    call = instanceView_n12_call
}

instanceView_n12_call : Call {
    component = ui::kit::kitPropertyName
    arguments = [instanceView_n12_a_id]
    slots = [instanceView_n12_children]
}

instanceView_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "field"
}

instanceView_n12_children : SlotFill {
    slot = "children"
    content = [instanceView_n12_text]
}

instanceView_n12_text : Body {
    form = TextRuns
    runs = instanceView_n12_runs
}

instanceView_n12_runs : TextRuns {
    runs = [instanceView_n12_r0]
}

instanceView_n12_r0 : Run {
    form = Binding
    binding = instanceView_n12_r0_v
}

instanceView_n12_r0_v : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n13 : Body {
    form = Call
    call = instanceView_n13_call
}

instanceView_n13_call : Call {
    component = ui::kit::kitPropertyValue
    arguments = [instanceView_n13_a_id]
    slots = [instanceView_n13_children]
}

instanceView_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "error"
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
    runs = [instanceView_n13_r0, instanceView_n13_r1]
}

instanceView_n13_r0 : Run {
    form = Literal
    literal = "run error "
}

instanceView_n13_r1 : Run {
    form = Binding
    binding = instanceView_n13_r1_v
}

instanceView_n13_r1_v : Binding {
    expression = "failure.runError"
    dependencies = ["failure.runError"]
}

instanceView_n14 : Body {
    form = Call
    call = instanceView_n14_call
}

instanceView_n14_call : Call {
    component = ui::kit::kitActionRow
    arguments = [instanceView_n14_a_id]
    slots = [instanceView_n14_children]
}

instanceView_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events"
}

instanceView_n14_children : SlotFill {
    slot = "children"
    content = [instanceView_n15]
}

instanceView_n15 : Body {
    form = Repeat
    repeat = instanceView_n15_repeat
}

instanceView_n15_repeat : Repeat {
    collection = instanceView_n15_of
    item = "event"
    key = instanceView_n16_key
    body = instanceView_n16
}

instanceView_n15_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

instanceView_n16_key : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

instanceView_n16 : Body {
    form = Call
    call = instanceView_n16_call
}

instanceView_n16_call : Call {
    component = eventForm
    arguments = [instanceView_n16_a_type, instanceView_n16_a_instance, instanceView_n16_a_event]
}

instanceView_n16_a_type : Argument {
    parameter = "type"
    form = Binding
    value = instanceView_n16_a_type_v
}

instanceView_n16_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

instanceView_n16_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = instanceView_n16_a_instance_v
}

instanceView_n16_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

instanceView_n16_a_event : Argument {
    parameter = "event"
    form = Binding
    value = instanceView_n16_a_event_v
}

instanceView_n16_a_event_v : Binding {
    expression = "event"
    dependencies = ["event"]
}
