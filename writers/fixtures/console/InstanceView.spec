spec 0.1

package ui::console

use ui::{Argument, Binding, Body, Call, Component, Parameter, Repeat, Run, SlotFill, TextRuns}

# One instance, its state, every field value or the run error of a field in error, and one form per event.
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
    content = [instanceView_n1, instanceView_n4, instanceView_n9]
}

instanceView_n1 : Body {
    form = Call
    call = instanceView_n1_call
}

instanceView_n1_call : Call {
    component = ui::kit::kitInline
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
    component = ui::kit::kitSubheading
    arguments = [instanceView_n2_a_id]
    slots = [instanceView_n2_children]
}

instanceView_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "id"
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
    form = Call
    call = instanceView_n3_call
}

instanceView_n3_call : Call {
    component = ui::kit::kitBadge
    arguments = [instanceView_n3_a_id]
    slots = [instanceView_n3_children]
}

instanceView_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "state"
}

instanceView_n3_children : SlotFill {
    slot = "children"
    content = [instanceView_n3_text]
}

instanceView_n3_text : Body {
    form = TextRuns
    runs = instanceView_n3_runs
}

instanceView_n3_runs : TextRuns {
    runs = [instanceView_n3_r0]
}

instanceView_n3_r0 : Run {
    form = Binding
    binding = instanceView_n3_r0_v
}

instanceView_n3_r0_v : Binding {
    expression = "instance.state"
    dependencies = ["instance.state"]
}

instanceView_n4 : Body {
    form = Call
    call = instanceView_n4_call
}

instanceView_n4_call : Call {
    component = ui::kit::kitCollection
    arguments = [instanceView_n4_a_id, instanceView_n4_a_label]
    slots = [instanceView_n4_children]
}

instanceView_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "values"
}

instanceView_n4_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Values"
}

instanceView_n4_children : SlotFill {
    slot = "children"
    content = [instanceView_n5, instanceView_n7]
}

instanceView_n5 : Body {
    form = Repeat
    repeat = instanceView_n5_repeat
}

instanceView_n5_repeat : Repeat {
    collection = instanceView_n5_of
    item = "entry"
    key = instanceView_n6_key
    body = instanceView_n6
}

instanceView_n5_of : Binding {
    expression = "instance.values"
    resultType = "List"
    dependencies = ["instance.values"]
}

instanceView_n6_key : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView_n6 : Body {
    form = Call
    call = instanceView_n6_call
}

instanceView_n6_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView_n6_a_id]
    slots = [instanceView_n6_children]
}

instanceView_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

instanceView_n6_children : SlotFill {
    slot = "children"
    content = [instanceView_n6_text]
}

instanceView_n6_text : Body {
    form = TextRuns
    runs = instanceView_n6_runs
}

instanceView_n6_runs : TextRuns {
    runs = [instanceView_n6_r0, instanceView_n6_r1, instanceView_n6_r2]
}

instanceView_n6_r0 : Run {
    form = Binding
    binding = instanceView_n6_r0_v
}

instanceView_n6_r0_v : Binding {
    expression = "entry.field"
    dependencies = ["entry.field"]
}

instanceView_n6_r1 : Run {
    form = Literal
    literal = " = "
}

instanceView_n6_r2 : Run {
    form = Binding
    binding = instanceView_n6_r2_v
}

instanceView_n6_r2_v : Binding {
    expression = "entry.value"
    dependencies = ["entry.value"]
}

instanceView_n7 : Body {
    form = Repeat
    repeat = instanceView_n7_repeat
}

instanceView_n7_repeat : Repeat {
    collection = instanceView_n7_of
    item = "failure"
    key = instanceView_n8_key
    body = instanceView_n8
}

instanceView_n7_of : Binding {
    expression = "instance.runErrors"
    resultType = "List"
    dependencies = ["instance.runErrors"]
}

instanceView_n8_key : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n8 : Body {
    form = Call
    call = instanceView_n8_call
}

instanceView_n8_call : Call {
    component = ui::kit::kitParagraph
    arguments = [instanceView_n8_a_id]
    slots = [instanceView_n8_children]
}

instanceView_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "run-error"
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
    runs = [instanceView_n8_r0, instanceView_n8_r1, instanceView_n8_r2]
}

instanceView_n8_r0 : Run {
    form = Binding
    binding = instanceView_n8_r0_v
}

instanceView_n8_r0_v : Binding {
    expression = "failure.field"
    dependencies = ["failure.field"]
}

instanceView_n8_r1 : Run {
    form = Literal
    literal = ": run error "
}

instanceView_n8_r2 : Run {
    form = Binding
    binding = instanceView_n8_r2_v
}

instanceView_n8_r2_v : Binding {
    expression = "failure.runError"
    dependencies = ["failure.runError"]
}

instanceView_n9 : Body {
    form = Call
    call = instanceView_n9_call
}

instanceView_n9_call : Call {
    component = ui::kit::kitStack
    arguments = [instanceView_n9_a_id]
    slots = [instanceView_n9_children]
}

instanceView_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "events"
}

instanceView_n9_children : SlotFill {
    slot = "children"
    content = [instanceView_n10]
}

instanceView_n10 : Body {
    form = Repeat
    repeat = instanceView_n10_repeat
}

instanceView_n10_repeat : Repeat {
    collection = instanceView_n10_of
    item = "event"
    key = instanceView_n11_key
    body = instanceView_n11
}

instanceView_n10_of : Binding {
    expression = "type.events"
    resultType = "List"
    dependencies = ["type.events"]
}

instanceView_n11_key : Binding {
    expression = "event.name"
    dependencies = ["event.name"]
}

instanceView_n11 : Body {
    form = Call
    call = instanceView_n11_call
}

instanceView_n11_call : Call {
    component = eventForm
    arguments = [instanceView_n11_a_type, instanceView_n11_a_instance, instanceView_n11_a_event]
}

instanceView_n11_a_type : Argument {
    parameter = "type"
    form = Binding
    value = instanceView_n11_a_type_v
}

instanceView_n11_a_type_v : Binding {
    expression = "type"
    dependencies = ["type"]
}

instanceView_n11_a_instance : Argument {
    parameter = "instance"
    form = Binding
    value = instanceView_n11_a_instance_v
}

instanceView_n11_a_instance_v : Binding {
    expression = "instance"
    dependencies = ["instance"]
}

instanceView_n11_a_event : Argument {
    parameter = "event"
    form = Binding
    value = instanceView_n11_a_event_v
}

instanceView_n11_a_event_v : Binding {
    expression = "event"
    dependencies = ["event"]
}
