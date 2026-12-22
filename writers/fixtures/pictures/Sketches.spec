spec 0.1

package pictures

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# Pictures a screen shows by naming a resource of the model; one named by its label, one as decoration beside the text it illustrates, and one in each row of a repetition.
sketches : Component {
    symbol = "Sketches"
    parameters = [sketches_p_shapes]
    body = sketches_n0
}

sketches_p_shapes : Parameter {
    name = "shapes"
    valueType = "List<gallery::Shape>"
}

sketches_n0 : Body {
    form = Call
    call = sketches_n0_call
}

sketches_n0_call : Call {
    component = ui::kit::kitStack
    arguments = [sketches_n0_a_id]
    slots = [sketches_n0_children]
}

sketches_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "pictures"
}

sketches_n0_children : SlotFill {
    slot = "children"
    content = [sketches_n1, sketches_n2, sketches_n5]
}

sketches_n1 : Body {
    form = Element
    element = sketches_n1_el
}

sketches_n1_el : Element {
    id = "mark"
    kind = Image
    source = gallery::mark
    semantics = sketches_n1_sem
}

sketches_n1_sem : Semantics {
    label = sketches_n1_label
}

sketches_n1_label : TextRuns {
    runs = [sketches_n1_label_r0]
}

sketches_n1_label_r0 : Run {
    form = Literal
    literal = "A ring"
}

sketches_n2 : Body {
    form = Call
    call = sketches_n2_call
}

sketches_n2_call : Call {
    component = ui::kit::kitInline
    arguments = [sketches_n2_a_id]
    slots = [sketches_n2_children]
}

sketches_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "line"
}

sketches_n2_children : SlotFill {
    slot = "children"
    content = [sketches_n3, sketches_n4]
}

sketches_n3 : Body {
    form = Element
    element = sketches_n3_el
}

sketches_n3_el : Element {
    id = "ornament"
    kind = Image
    source = gallery::mark
    appearance = sketches_n3_app
    semantics = sketches_n3_sem
}

sketches_n3_app : Appearance {
    variant = sketches_n3_variant
}

sketches_n3_variant : TextRuns {
    runs = [sketches_n3_variant_r0]
}

sketches_n3_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

sketches_n3_sem : Semantics {
    decorative = true
}

sketches_n4 : Body {
    form = Call
    call = sketches_n4_call
}

sketches_n4_call : Call {
    component = ui::kit::kitParagraph
    arguments = [sketches_n4_a_id]
    slots = [sketches_n4_children]
}

sketches_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

sketches_n4_children : SlotFill {
    slot = "children"
    content = [sketches_n4_text]
}

sketches_n4_text : Body {
    form = TextRuns
    runs = sketches_n4_runs
}

sketches_n4_runs : TextRuns {
    runs = [sketches_n4_r0]
}

sketches_n4_r0 : Run {
    form = Literal
    literal = "Rings"
}

sketches_n5 : Body {
    form = Repeat
    repeat = sketches_n5_repeat
}

sketches_n5_repeat : Repeat {
    collection = sketches_n5_of
    item = "s"
    key = sketches_n6_key
    body = sketches_n6
}

sketches_n5_of : Binding {
    expression = "shapes"
    resultType = "List"
    dependencies = ["shapes"]
}

sketches_n6_key : Binding {
    expression = "s.id"
    dependencies = ["s.id"]
}

sketches_n6 : Body {
    form = Element
    element = sketches_n6_el
}

sketches_n6_el : Element {
    id = "shape"
    kind = Row
    children = [sketches_n7, sketches_n8]
}

sketches_n7 : Body {
    form = Element
    element = sketches_n7_el
}

sketches_n7_el : Element {
    id = "icon"
    kind = Image
    source = gallery::tile
    appearance = sketches_n7_app
    semantics = sketches_n7_sem
}

sketches_n7_app : Appearance {
    variant = sketches_n7_variant
}

sketches_n7_variant : TextRuns {
    runs = [sketches_n7_variant_r0]
}

sketches_n7_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

sketches_n7_sem : Semantics {
    decorative = true
}

sketches_n8 : Body {
    form = Call
    call = sketches_n8_call
}

sketches_n8_call : Call {
    component = ui::kit::kitParagraph
    arguments = [sketches_n8_a_id]
    slots = [sketches_n8_children]
}

sketches_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

sketches_n8_children : SlotFill {
    slot = "children"
    content = [sketches_n8_text]
}

sketches_n8_text : Body {
    form = TextRuns
    runs = sketches_n8_runs
}

sketches_n8_runs : TextRuns {
    runs = [sketches_n8_r0]
}

sketches_n8_r0 : Run {
    form = Binding
    binding = sketches_n8_r0_v
}

sketches_n8_r0_v : Binding {
    expression = "s.name"
    dependencies = ["s.name"]
}
