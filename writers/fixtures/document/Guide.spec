spec 0.1

use ui::{Argument, Binding, Body, Call, Component, Run, SlotFill, TextRuns}

# A static guide in the document kinds that ui-web renders for documents, with a heading of every level.
guide : Component {
    symbol = "Guide"
    body = guide_n0
}

guide_n0 : Body {
    form = Call
    call = guide_n0_call
}

guide_n0_call : Call {
    component = kitStack
    arguments = [guide_n0_a_id]
    slots = [guide_n0_children]
}

guide_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "guide"
}

guide_n0_children : SlotFill {
    slot = "children"
    content = [guide_n1, guide_n2, guide_n3, guide_n4, guide_n5, guide_n6, guide_n7]
}

guide_n1 : Body {
    form = Call
    call = guide_n1_call
}

guide_n1_call : Call {
    component = kitSectionHeading
    arguments = [guide_n1_a_id, guide_n1_a_level]
    slots = [guide_n1_children]
}

guide_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

guide_n1_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n1_a_level_v
}

guide_n1_a_level_v : Binding {
    expression = "1"
}

guide_n1_children : SlotFill {
    slot = "children"
    content = [guide_n1_text]
}

guide_n1_text : Body {
    form = TextRuns
    runs = guide_n1_runs
}

guide_n1_runs : TextRuns {
    runs = [guide_n1_r0]
}

guide_n1_r0 : Run {
    form = Literal
    literal = "Shop guide"
}

guide_n2 : Body {
    form = Call
    call = guide_n2_call
}

guide_n2_call : Call {
    component = kitParagraph
    arguments = [guide_n2_a_id]
    slots = [guide_n2_children]
}

guide_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "intro"
}

guide_n2_children : SlotFill {
    slot = "children"
    content = [guide_n2_text]
}

guide_n2_text : Body {
    form = TextRuns
    runs = guide_n2_runs
}

guide_n2_runs : TextRuns {
    runs = [guide_n2_r0]
}

guide_n2_r0 : Run {
    form = Literal
    literal = "How the shop writes its catalog."
}

guide_n3 : Body {
    form = Call
    call = guide_n3_call
}

guide_n3_call : Call {
    component = kitSectionHeading
    arguments = [guide_n3_a_id, guide_n3_a_level]
    slots = [guide_n3_children]
}

guide_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "catalog"
}

guide_n3_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n3_a_level_v
}

guide_n3_a_level_v : Binding {
    expression = "2"
}

guide_n3_children : SlotFill {
    slot = "children"
    content = [guide_n3_text]
}

guide_n3_text : Body {
    form = TextRuns
    runs = guide_n3_runs
}

guide_n3_runs : TextRuns {
    runs = [guide_n3_r0]
}

guide_n3_r0 : Run {
    form = Literal
    literal = "Catalog"
}

guide_n4 : Body {
    form = Call
    call = guide_n4_call
}

guide_n4_call : Call {
    component = kitSectionHeading
    arguments = [guide_n4_a_id, guide_n4_a_level]
    slots = [guide_n4_children]
}

guide_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "products"
}

guide_n4_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n4_a_level_v
}

guide_n4_a_level_v : Binding {
    expression = "3"
}

guide_n4_children : SlotFill {
    slot = "children"
    content = [guide_n4_text]
}

guide_n4_text : Body {
    form = TextRuns
    runs = guide_n4_runs
}

guide_n4_runs : TextRuns {
    runs = [guide_n4_r0]
}

guide_n4_r0 : Run {
    form = Literal
    literal = "Products"
}

guide_n5 : Body {
    form = Call
    call = guide_n5_call
}

guide_n5_call : Call {
    component = kitSectionHeading
    arguments = [guide_n5_a_id, guide_n5_a_level]
    slots = [guide_n5_children]
}

guide_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "prices"
}

guide_n5_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n5_a_level_v
}

guide_n5_a_level_v : Binding {
    expression = "4"
}

guide_n5_children : SlotFill {
    slot = "children"
    content = [guide_n5_text]
}

guide_n5_text : Body {
    form = TextRuns
    runs = guide_n5_runs
}

guide_n5_runs : TextRuns {
    runs = [guide_n5_r0]
}

guide_n5_r0 : Run {
    form = Literal
    literal = "Prices"
}

guide_n6 : Body {
    form = Call
    call = guide_n6_call
}

guide_n6_call : Call {
    component = kitSectionHeading
    arguments = [guide_n6_a_id, guide_n6_a_level]
    slots = [guide_n6_children]
}

guide_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "taxes"
}

guide_n6_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n6_a_level_v
}

guide_n6_a_level_v : Binding {
    expression = "5"
}

guide_n6_children : SlotFill {
    slot = "children"
    content = [guide_n6_text]
}

guide_n6_text : Body {
    form = TextRuns
    runs = guide_n6_runs
}

guide_n6_runs : TextRuns {
    runs = [guide_n6_r0]
}

guide_n6_r0 : Run {
    form = Literal
    literal = "Taxes"
}

guide_n7 : Body {
    form = Call
    call = guide_n7_call
}

guide_n7_call : Call {
    component = kitSectionHeading
    arguments = [guide_n7_a_id, guide_n7_a_level]
    slots = [guide_n7_children]
}

guide_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rounding"
}

guide_n7_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n7_a_level_v
}

guide_n7_a_level_v : Binding {
    expression = "6"
}

guide_n7_children : SlotFill {
    slot = "children"
    content = [guide_n7_text]
}

guide_n7_text : Body {
    form = TextRuns
    runs = guide_n7_runs
}

guide_n7_runs : TextRuns {
    runs = [guide_n7_r0]
}

guide_n7_r0 : Run {
    form = Literal
    literal = "Rounding"
}
