spec 0.1

use ui::{Argument, Binding, Body, Call, Component, Run, SlotFill, TextRuns}

# A static guide in the kinds of a document's blocks, which ui-web renders without script.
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
    content = [guide_n1, guide_n2, guide_n3, guide_n4, guide_n8, guide_n9, guide_n10, guide_n13, guide_n14, guide_n15]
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
    component = kitBulletList
    arguments = [guide_n4_a_id]
    slots = [guide_n4_children]
}

guide_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "kinds"
}

guide_n4_children : SlotFill {
    slot = "children"
    content = [guide_n5, guide_n6, guide_n7]
}

guide_n5 : Body {
    form = Call
    call = guide_n5_call
}

guide_n5_call : Call {
    component = kitItem
    arguments = [guide_n5_a_id]
    slots = [guide_n5_children]
}

guide_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "fruit"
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
    literal = "Fruit"
}

guide_n6 : Body {
    form = Call
    call = guide_n6_call
}

guide_n6_call : Call {
    component = kitItem
    arguments = [guide_n6_a_id]
    slots = [guide_n6_children]
}

guide_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "bread"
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
    literal = "Bread"
}

guide_n7 : Body {
    form = Call
    call = guide_n7_call
}

guide_n7_call : Call {
    component = kitItem
    arguments = [guide_n7_a_id]
    slots = [guide_n7_children]
}

guide_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "cheese"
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
    literal = "Cheese"
}

guide_n8 : Body {
    form = Call
    call = guide_n8_call
}

guide_n8_call : Call {
    component = kitSectionHeading
    arguments = [guide_n8_a_id, guide_n8_a_level]
    slots = [guide_n8_children]
}

guide_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "products"
}

guide_n8_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n8_a_level_v
}

guide_n8_a_level_v : Binding {
    expression = "3"
}

guide_n8_children : SlotFill {
    slot = "children"
    content = [guide_n8_text]
}

guide_n8_text : Body {
    form = TextRuns
    runs = guide_n8_runs
}

guide_n8_runs : TextRuns {
    runs = [guide_n8_r0]
}

guide_n8_r0 : Run {
    form = Literal
    literal = "Products"
}

guide_n9 : Body {
    form = Call
    call = guide_n9_call
}

guide_n9_call : Call {
    component = kitSectionHeading
    arguments = [guide_n9_a_id, guide_n9_a_level]
    slots = [guide_n9_children]
}

guide_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "prices"
}

guide_n9_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n9_a_level_v
}

guide_n9_a_level_v : Binding {
    expression = "4"
}

guide_n9_children : SlotFill {
    slot = "children"
    content = [guide_n9_text]
}

guide_n9_text : Body {
    form = TextRuns
    runs = guide_n9_runs
}

guide_n9_runs : TextRuns {
    runs = [guide_n9_r0]
}

guide_n9_r0 : Run {
    form = Literal
    literal = "Prices"
}

guide_n10 : Body {
    form = Call
    call = guide_n10_call
}

guide_n10_call : Call {
    component = kitNumberedList
    arguments = [guide_n10_a_id]
    slots = [guide_n10_children]
}

guide_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

guide_n10_children : SlotFill {
    slot = "children"
    content = [guide_n11, guide_n12]
}

guide_n11 : Body {
    form = Call
    call = guide_n11_call
}

guide_n11_call : Call {
    component = kitItem
    arguments = [guide_n11_a_id]
    slots = [guide_n11_children]
}

guide_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "weigh"
}

guide_n11_children : SlotFill {
    slot = "children"
    content = [guide_n11_text]
}

guide_n11_text : Body {
    form = TextRuns
    runs = guide_n11_runs
}

guide_n11_runs : TextRuns {
    runs = [guide_n11_r0]
}

guide_n11_r0 : Run {
    form = Literal
    literal = "Weigh the goods"
}

guide_n12 : Body {
    form = Call
    call = guide_n12_call
}

guide_n12_call : Call {
    component = kitItem
    arguments = [guide_n12_a_id]
    slots = [guide_n12_children]
}

guide_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "price"
}

guide_n12_children : SlotFill {
    slot = "children"
    content = [guide_n12_text]
}

guide_n12_text : Body {
    form = TextRuns
    runs = guide_n12_runs
}

guide_n12_runs : TextRuns {
    runs = [guide_n12_r0]
}

guide_n12_r0 : Run {
    form = Literal
    literal = "Price them by weight"
}

guide_n13 : Body {
    form = Call
    call = guide_n13_call
}

guide_n13_call : Call {
    component = kitSectionHeading
    arguments = [guide_n13_a_id, guide_n13_a_level]
    slots = [guide_n13_children]
}

guide_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "taxes"
}

guide_n13_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n13_a_level_v
}

guide_n13_a_level_v : Binding {
    expression = "5"
}

guide_n13_children : SlotFill {
    slot = "children"
    content = [guide_n13_text]
}

guide_n13_text : Body {
    form = TextRuns
    runs = guide_n13_runs
}

guide_n13_runs : TextRuns {
    runs = [guide_n13_r0]
}

guide_n13_r0 : Run {
    form = Literal
    literal = "Taxes"
}

guide_n14 : Body {
    form = Call
    call = guide_n14_call
}

guide_n14_call : Call {
    component = kitQuotation
    arguments = [guide_n14_a_id]
    slots = [guide_n14_children]
}

guide_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rule"
}

guide_n14_children : SlotFill {
    slot = "children"
    content = [guide_n14_text]
}

guide_n14_text : Body {
    form = TextRuns
    runs = guide_n14_runs
}

guide_n14_runs : TextRuns {
    runs = [guide_n14_r0]
}

guide_n14_r0 : Run {
    form = Literal
    literal = "Every price includes the tax of the day it is paid."
}

guide_n15 : Body {
    form = Call
    call = guide_n15_call
}

guide_n15_call : Call {
    component = kitSectionHeading
    arguments = [guide_n15_a_id, guide_n15_a_level]
    slots = [guide_n15_children]
}

guide_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rounding"
}

guide_n15_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n15_a_level_v
}

guide_n15_a_level_v : Binding {
    expression = "6"
}

guide_n15_children : SlotFill {
    slot = "children"
    content = [guide_n15_text]
}

guide_n15_text : Body {
    form = TextRuns
    runs = guide_n15_runs
}

guide_n15_runs : TextRuns {
    runs = [guide_n15_r0]
}

guide_n15_r0 : Run {
    form = Literal
    literal = "Rounding"
}
