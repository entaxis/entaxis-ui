spec 0.1

package document

use ui::{Argument, Binding, Body, Call, Component, Element, Run, SlotFill, TextRuns}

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
    component = ui::kit::kitStack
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
    content = [guide_n1, guide_n2, guide_n3, guide_n4, guide_n8, guide_n9, guide_n20, guide_n21, guide_n24, guide_n25, guide_n26, guide_n27, guide_n28]
}

guide_n1 : Body {
    form = Call
    call = guide_n1_call
}

guide_n1_call : Call {
    component = ui::kit::kitSectionHeading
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
    component = ui::kit::kitParagraph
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
    component = ui::kit::kitSectionHeading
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
    component = ui::kit::kitBulletList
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
    component = ui::kit::kitItem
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
    component = ui::kit::kitItem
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
    component = ui::kit::kitItem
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
    component = ui::kit::kitSectionHeading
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
    component = ui::kit::kitDataTable
    arguments = [guide_n9_a_id]
    slots = [guide_n9_children]
}

guide_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "table"
}

guide_n9_children : SlotFill {
    slot = "children"
    content = [guide_n10, guide_n11, guide_n14, guide_n17]
}

guide_n10 : Body {
    form = Call
    call = guide_n10_call
}

guide_n10_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [guide_n10_a_id]
    slots = [guide_n10_children]
}

guide_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

guide_n10_children : SlotFill {
    slot = "children"
    content = [guide_n10_text]
}

guide_n10_text : Body {
    form = TextRuns
    runs = guide_n10_runs
}

guide_n10_runs : TextRuns {
    runs = [guide_n10_r0]
}

guide_n10_r0 : Run {
    form = Literal
    literal = "Products and their prices"
}

guide_n11 : Body {
    form = Element
    element = guide_n11_el
}

guide_n11_el : Element {
    id = "head"
    kind = TableRow
    children = [guide_n12, guide_n13]
}

guide_n12 : Body {
    form = Call
    call = guide_n12_call
}

guide_n12_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [guide_n12_a_id]
    slots = [guide_n12_children]
}

guide_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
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
    literal = "Product"
}

guide_n13 : Body {
    form = Call
    call = guide_n13_call
}

guide_n13_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [guide_n13_a_id]
    slots = [guide_n13_children]
}

guide_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "price"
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
    literal = "Price"
}

guide_n14 : Body {
    form = Element
    element = guide_n14_el
}

guide_n14_el : Element {
    id = "apple"
    kind = TableRow
    children = [guide_n15, guide_n16]
}

guide_n15 : Body {
    form = Call
    call = guide_n15_call
}

guide_n15_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [guide_n15_a_id]
    slots = [guide_n15_children]
}

guide_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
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
    literal = "Apple"
}

guide_n16 : Body {
    form = Call
    call = guide_n16_call
}

guide_n16_call : Call {
    component = ui::kit::kitTableCell
    arguments = [guide_n16_a_id]
    slots = [guide_n16_children]
}

guide_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "price"
}

guide_n16_children : SlotFill {
    slot = "children"
    content = [guide_n16_text]
}

guide_n16_text : Body {
    form = TextRuns
    runs = guide_n16_runs
}

guide_n16_runs : TextRuns {
    runs = [guide_n16_r0]
}

guide_n16_r0 : Run {
    form = Literal
    literal = "2 per kilo"
}

guide_n17 : Body {
    form = Element
    element = guide_n17_el
}

guide_n17_el : Element {
    id = "rye"
    kind = TableRow
    children = [guide_n18, guide_n19]
}

guide_n18 : Body {
    form = Call
    call = guide_n18_call
}

guide_n18_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [guide_n18_a_id]
    slots = [guide_n18_children]
}

guide_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

guide_n18_children : SlotFill {
    slot = "children"
    content = [guide_n18_text]
}

guide_n18_text : Body {
    form = TextRuns
    runs = guide_n18_runs
}

guide_n18_runs : TextRuns {
    runs = [guide_n18_r0]
}

guide_n18_r0 : Run {
    form = Literal
    literal = "Rye bread"
}

guide_n19 : Body {
    form = Call
    call = guide_n19_call
}

guide_n19_call : Call {
    component = ui::kit::kitTableCell
    arguments = [guide_n19_a_id]
    slots = [guide_n19_children]
}

guide_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "price"
}

guide_n19_children : SlotFill {
    slot = "children"
    content = [guide_n19_text]
}

guide_n19_text : Body {
    form = TextRuns
    runs = guide_n19_runs
}

guide_n19_runs : TextRuns {
    runs = [guide_n19_r0]
}

guide_n19_r0 : Run {
    form = Literal
    literal = "4 per loaf"
}

guide_n20 : Body {
    form = Call
    call = guide_n20_call
}

guide_n20_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [guide_n20_a_id, guide_n20_a_level]
    slots = [guide_n20_children]
}

guide_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "prices"
}

guide_n20_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n20_a_level_v
}

guide_n20_a_level_v : Binding {
    expression = "4"
}

guide_n20_children : SlotFill {
    slot = "children"
    content = [guide_n20_text]
}

guide_n20_text : Body {
    form = TextRuns
    runs = guide_n20_runs
}

guide_n20_runs : TextRuns {
    runs = [guide_n20_r0]
}

guide_n20_r0 : Run {
    form = Literal
    literal = "Prices"
}

guide_n21 : Body {
    form = Call
    call = guide_n21_call
}

guide_n21_call : Call {
    component = ui::kit::kitNumberedList
    arguments = [guide_n21_a_id]
    slots = [guide_n21_children]
}

guide_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "steps"
}

guide_n21_children : SlotFill {
    slot = "children"
    content = [guide_n22, guide_n23]
}

guide_n22 : Body {
    form = Call
    call = guide_n22_call
}

guide_n22_call : Call {
    component = ui::kit::kitItem
    arguments = [guide_n22_a_id]
    slots = [guide_n22_children]
}

guide_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "weigh"
}

guide_n22_children : SlotFill {
    slot = "children"
    content = [guide_n22_text]
}

guide_n22_text : Body {
    form = TextRuns
    runs = guide_n22_runs
}

guide_n22_runs : TextRuns {
    runs = [guide_n22_r0]
}

guide_n22_r0 : Run {
    form = Literal
    literal = "Weigh the goods"
}

guide_n23 : Body {
    form = Call
    call = guide_n23_call
}

guide_n23_call : Call {
    component = ui::kit::kitItem
    arguments = [guide_n23_a_id]
    slots = [guide_n23_children]
}

guide_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "price"
}

guide_n23_children : SlotFill {
    slot = "children"
    content = [guide_n23_text]
}

guide_n23_text : Body {
    form = TextRuns
    runs = guide_n23_runs
}

guide_n23_runs : TextRuns {
    runs = [guide_n23_r0]
}

guide_n23_r0 : Run {
    form = Literal
    literal = "Price them by weight"
}

guide_n24 : Body {
    form = Call
    call = guide_n24_call
}

guide_n24_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [guide_n24_a_id, guide_n24_a_level]
    slots = [guide_n24_children]
}

guide_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "taxes"
}

guide_n24_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n24_a_level_v
}

guide_n24_a_level_v : Binding {
    expression = "5"
}

guide_n24_children : SlotFill {
    slot = "children"
    content = [guide_n24_text]
}

guide_n24_text : Body {
    form = TextRuns
    runs = guide_n24_runs
}

guide_n24_runs : TextRuns {
    runs = [guide_n24_r0]
}

guide_n24_r0 : Run {
    form = Literal
    literal = "Taxes"
}

guide_n25 : Body {
    form = Call
    call = guide_n25_call
}

guide_n25_call : Call {
    component = ui::kit::kitQuotation
    arguments = [guide_n25_a_id]
    slots = [guide_n25_children]
}

guide_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rule"
}

guide_n25_children : SlotFill {
    slot = "children"
    content = [guide_n25_text]
}

guide_n25_text : Body {
    form = TextRuns
    runs = guide_n25_runs
}

guide_n25_runs : TextRuns {
    runs = [guide_n25_r0]
}

guide_n25_r0 : Run {
    form = Literal
    literal = "Every price includes the tax of the day it is paid."
}

guide_n26 : Body {
    form = Call
    call = guide_n26_call
}

guide_n26_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [guide_n26_a_id, guide_n26_a_level]
    slots = [guide_n26_children]
}

guide_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rounding"
}

guide_n26_a_level : Argument {
    parameter = "level"
    form = Binding
    value = guide_n26_a_level_v
}

guide_n26_a_level_v : Binding {
    expression = "6"
}

guide_n26_children : SlotFill {
    slot = "children"
    content = [guide_n26_text]
}

guide_n26_text : Body {
    form = TextRuns
    runs = guide_n26_runs
}

guide_n26_runs : TextRuns {
    runs = [guide_n26_r0]
}

guide_n26_r0 : Run {
    form = Literal
    literal = "Rounding"
}

guide_n27 : Body {
    form = Call
    call = guide_n27_call
}

guide_n27_call : Call {
    component = ui::kit::kitParagraph
    arguments = [guide_n27_a_id]
    slots = [guide_n27_children]
}

guide_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "check-note"
}

guide_n27_children : SlotFill {
    slot = "children"
    content = [guide_n27_text]
}

guide_n27_text : Body {
    form = TextRuns
    runs = guide_n27_runs
}

guide_n27_runs : TextRuns {
    runs = [guide_n27_r0]
}

guide_n27_r0 : Run {
    form = Literal
    literal = "Check the catalog before it is published:"
}

guide_n28 : Body {
    form = Call
    call = guide_n28_call
}

guide_n28_call : Call {
    component = ui::kit::kitCode
    arguments = [guide_n28_a_id, guide_n28_a_language]
    slots = [guide_n28_children]
}

guide_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "check"
}

guide_n28_a_language : Argument {
    parameter = "language"
    form = Literal
    literal = "shell"
}

guide_n28_children : SlotFill {
    slot = "children"
    content = [guide_n28_text]
}

guide_n28_text : Body {
    form = TextRuns
    runs = guide_n28_runs
}

guide_n28_runs : TextRuns {
    runs = [guide_n28_r0]
}

guide_n28_r0 : Run {
    form = Literal
    literal = "spec check catalog"
}
