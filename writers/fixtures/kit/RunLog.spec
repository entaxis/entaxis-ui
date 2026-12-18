spec 0.1

package ui::kit

use ui::{Appearance, Argument, Binding, Body, Call, Choose, Component, Element, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The lines a run in the page wrote, oldest first, each toned by its stream, in a scrolling log that keeps its end in view and announces new lines; above them, the count of the lines dropped past the run's keep, named by droppedLabel.
kitRunLog : Component {
    symbol = "RunLog"
    parameters = [kitRunLog_p_id, kitRunLog_p_label, kitRunLog_p_lines, kitRunLog_p_dropped, kitRunLog_p_droppedLabel]
    body = kitRunLog_n0
}

kitRunLog_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitRunLog_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitRunLog_p_lines : Parameter {
    name = "lines"
    valueType = "List<ui::OutputLine>"
}

kitRunLog_p_dropped : Parameter {
    name = "dropped"
    valueType = "Natural"
}

kitRunLog_p_droppedLabel : Parameter {
    name = "droppedLabel"
    valueType = "Text"
    default = "earlier lines dropped"
}

kitRunLog_n0 : Body {
    form = Element
    element = kitRunLog_n0_el
}

kitRunLog_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitRunLog_n0_id
    appearance = kitRunLog_n0_app
    semantics = kitRunLog_n0_sem
    children = [kitRunLog_n1, kitRunLog_n3]
}

kitRunLog_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitRunLog_n0_app : Appearance {
    variant = kitRunLog_n0_variant
}

kitRunLog_n0_variant : TextRuns {
    runs = [kitRunLog_n0_variant_r0]
}

kitRunLog_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-run"
}

kitRunLog_n0_sem : Semantics {
    role = Group
}

kitRunLog_n1 : Body {
    form = Choose
    choose = kitRunLog_n1_choose
}

kitRunLog_n1_choose : Choose {
    predicate = kitRunLog_n1_test
    thenBody = kitRunLog_n2
}

kitRunLog_n1_test : Binding {
    expression = "dropped > 0"
    resultType = "Bool"
    dependencies = ["dropped"]
}

kitRunLog_n2 : Body {
    form = Call
    call = kitRunLog_n2_call
}

kitRunLog_n2_call : Call {
    component = kitLabel
    arguments = [kitRunLog_n2_a_id]
    slots = [kitRunLog_n2_children]
}

kitRunLog_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "dropped"
}

kitRunLog_n2_children : SlotFill {
    slot = "children"
    content = [kitRunLog_n2_text]
}

kitRunLog_n2_text : Body {
    form = TextRuns
    runs = kitRunLog_n2_runs
}

kitRunLog_n2_runs : TextRuns {
    runs = [kitRunLog_n2_r0, kitRunLog_n2_r1, kitRunLog_n2_r2]
}

kitRunLog_n2_r0 : Run {
    form = Binding
    binding = kitRunLog_n2_r0_v
}

kitRunLog_n2_r0_v : Binding {
    expression = "dropped"
    dependencies = ["dropped"]
}

kitRunLog_n2_r1 : Run {
    form = Literal
    literal = " "
}

kitRunLog_n2_r2 : Run {
    form = Binding
    binding = kitRunLog_n2_r2_v
}

kitRunLog_n2_r2_v : Binding {
    expression = "droppedLabel"
    dependencies = ["droppedLabel"]
}

kitRunLog_n3 : Body {
    form = Element
    element = kitRunLog_n3_el
}

kitRunLog_n3_el : Element {
    id = "log"
    kind = Column
    appearance = kitRunLog_n3_app
    semantics = kitRunLog_n3_sem
    children = [kitRunLog_n4]
}

kitRunLog_n3_app : Appearance {
    variant = kitRunLog_n3_variant
}

kitRunLog_n3_variant : TextRuns {
    runs = [kitRunLog_n3_variant_r0]
}

kitRunLog_n3_variant_r0 : Run {
    form = Literal
    literal = "kit-run-log"
}

kitRunLog_n3_sem : Semantics {
    role = Log
    label = kitRunLog_n3_label
}

kitRunLog_n3_label : TextRuns {
    runs = [kitRunLog_n3_label_r0]
}

kitRunLog_n3_label_r0 : Run {
    form = Binding
    binding = kitRunLog_n3_label_r0_v
}

kitRunLog_n3_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}

kitRunLog_n4 : Body {
    form = Element
    element = kitRunLog_n4_el
}

kitRunLog_n4_el : Element {
    id = "lines"
    kind = Column
    appearance = kitRunLog_n4_app
    semantics = kitRunLog_n4_sem
    children = [kitRunLog_n5]
}

kitRunLog_n4_app : Appearance {
    variant = kitRunLog_n4_variant
}

kitRunLog_n4_variant : TextRuns {
    runs = [kitRunLog_n4_variant_r0]
}

kitRunLog_n4_variant_r0 : Run {
    form = Literal
    literal = "kit-run-lines"
}

kitRunLog_n4_sem : Semantics {
    role = Group
}

kitRunLog_n5 : Body {
    form = Repeat
    repeat = kitRunLog_n5_repeat
}

kitRunLog_n5_repeat : Repeat {
    collection = kitRunLog_n5_of
    item = "line"
    key = kitRunLog_n6_key
    body = kitRunLog_n6
}

kitRunLog_n5_of : Binding {
    expression = "lines"
    resultType = "List"
    dependencies = ["lines"]
}

kitRunLog_n6_key : Binding {
    expression = "line.seq"
    dependencies = ["line.seq"]
}

kitRunLog_n6 : Body {
    form = Call
    call = kitRunLog_n6_call
}

kitRunLog_n6_call : Call {
    component = kitRunLine
    arguments = [kitRunLog_n6_a_id, kitRunLog_n6_a_stream]
    slots = [kitRunLog_n6_children]
}

kitRunLog_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

kitRunLog_n6_a_stream : Argument {
    parameter = "stream"
    form = Binding
    value = kitRunLog_n6_a_stream_v
}

kitRunLog_n6_a_stream_v : Binding {
    expression = "line.stream"
    dependencies = ["line.stream"]
}

kitRunLog_n6_children : SlotFill {
    slot = "children"
    content = [kitRunLog_n6_text]
}

kitRunLog_n6_text : Body {
    form = TextRuns
    runs = kitRunLog_n6_runs
}

kitRunLog_n6_runs : TextRuns {
    runs = [kitRunLog_n6_r0]
}

kitRunLog_n6_r0 : Run {
    form = Binding
    binding = kitRunLog_n6_r0_v
}

kitRunLog_n6_r0_v : Binding {
    expression = "line.text"
    dependencies = ["line.text"]
}
