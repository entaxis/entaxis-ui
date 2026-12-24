spec 0.1

package harbour

use ui::{Argument, Body, Call, Component, Element, Run, Semantics, SlotFill, TextRuns}

# The lights of a synthetic harbour, a table that is wider than a narrow page.
lights : Component {
    symbol = "Lights"
    body = lights_n0
}

lights_n0 : Body {
    form = Call
    call = lights_n0_call
}

lights_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [lights_n0_a_id]
    slots = [lights_n0_children]
}

lights_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "site"
}

lights_n0_children : SlotFill {
    slot = "children"
    content = [lights_n1]
}

lights_n1 : Body {
    form = Element
    element = lights_n1_el
}

lights_n1_el : Element {
    id = "main"
    kind = Column
    semantics = lights_n1_sem
    children = [lights_n2, lights_n3]
}

lights_n1_sem : Semantics {
    role = Main
}

lights_n2 : Body {
    form = Call
    call = lights_n2_call
}

lights_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [lights_n2_a_id]
    slots = [lights_n2_children]
}

lights_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

lights_n2_children : SlotFill {
    slot = "children"
    content = [lights_n2_text]
}

lights_n2_text : Body {
    form = TextRuns
    runs = lights_n2_runs
}

lights_n2_runs : TextRuns {
    runs = [lights_n2_r0]
}

lights_n2_r0 : Run {
    form = Literal
    literal = "Harbour"
}

lights_n3 : Body {
    form = Call
    call = lights_n3_call
}

lights_n3_call : Call {
    component = ui::kit::kitDataTable
    arguments = [lights_n3_a_id]
    slots = [lights_n3_children]
}

lights_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lights"
}

lights_n3_children : SlotFill {
    slot = "children"
    content = [lights_n4, lights_n5, lights_n10, lights_n16]
}

lights_n4 : Body {
    form = Call
    call = lights_n4_call
}

lights_n4_call : Call {
    component = ui::kit::kitTableCaption
    arguments = [lights_n4_a_id]
    slots = [lights_n4_children]
}

lights_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "caption"
}

lights_n4_children : SlotFill {
    slot = "children"
    content = [lights_n4_text]
}

lights_n4_text : Body {
    form = TextRuns
    runs = lights_n4_runs
}

lights_n4_runs : TextRuns {
    runs = [lights_n4_r0]
}

lights_n4_r0 : Run {
    form = Literal
    literal = "Lights of the harbour"
}

lights_n5 : Body {
    form = Element
    element = lights_n5_el
}

lights_n5_el : Element {
    id = "head"
    kind = TableRow
    children = [lights_n6, lights_n7, lights_n8, lights_n9]
}

lights_n6 : Body {
    form = Call
    call = lights_n6_call
}

lights_n6_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [lights_n6_a_id]
    slots = [lights_n6_children]
}

lights_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

lights_n6_children : SlotFill {
    slot = "children"
    content = [lights_n6_text]
}

lights_n6_text : Body {
    form = TextRuns
    runs = lights_n6_runs
}

lights_n6_runs : TextRuns {
    runs = [lights_n6_r0]
}

lights_n6_r0 : Run {
    form = Literal
    literal = "Lighthouse"
}

lights_n7 : Body {
    form = Call
    call = lights_n7_call
}

lights_n7_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [lights_n7_a_id]
    slots = [lights_n7_children]
}

lights_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "keeper"
}

lights_n7_children : SlotFill {
    slot = "children"
    content = [lights_n7_text]
}

lights_n7_text : Body {
    form = TextRuns
    runs = lights_n7_runs
}

lights_n7_runs : TextRuns {
    runs = [lights_n7_r0]
}

lights_n7_r0 : Run {
    form = Literal
    literal = "Lighthouse-keeper"
}

lights_n8 : Body {
    form = Call
    call = lights_n8_call
}

lights_n8_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [lights_n8_a_id]
    slots = [lights_n8_children]
}

lights_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "light"
}

lights_n8_children : SlotFill {
    slot = "children"
    content = [lights_n8_text]
}

lights_n8_text : Body {
    form = TextRuns
    runs = lights_n8_runs
}

lights_n8_runs : TextRuns {
    runs = [lights_n8_r0]
}

lights_n8_r0 : Run {
    form = Literal
    literal = "Characteristic"
}

lights_n9 : Body {
    form = Call
    call = lights_n9_call
}

lights_n9_call : Call {
    component = ui::kit::kitTableHeader
    arguments = [lights_n9_a_id]
    slots = [lights_n9_children]
}

lights_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "range"
}

lights_n9_children : SlotFill {
    slot = "children"
    content = [lights_n9_text]
}

lights_n9_text : Body {
    form = TextRuns
    runs = lights_n9_runs
}

lights_n9_runs : TextRuns {
    runs = [lights_n9_r0]
}

lights_n9_r0 : Run {
    form = Literal
    literal = "Visibility-range"
}

lights_n10 : Body {
    form = Element
    element = lights_n10_el
}

lights_n10_el : Element {
    id = "north"
    kind = TableRow
    children = [lights_n11, lights_n13, lights_n14, lights_n15]
}

lights_n11 : Body {
    form = Call
    call = lights_n11_call
}

lights_n11_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n11_a_id]
    slots = [lights_n11_children]
}

lights_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

lights_n11_children : SlotFill {
    slot = "children"
    content = [lights_n12]
}

lights_n12 : Body {
    form = Call
    call = lights_n12_call
}

lights_n12_call : Call {
    component = ui::kit::kitTextLink
    arguments = [lights_n12_a_id, lights_n12_a_href]
    slots = [lights_n12_children]
}

lights_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "link"
}

lights_n12_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#site.main.title"
}

lights_n12_children : SlotFill {
    slot = "children"
    content = [lights_n12_text]
}

lights_n12_text : Body {
    form = TextRuns
    runs = lights_n12_runs
}

lights_n12_runs : TextRuns {
    runs = [lights_n12_r0]
}

lights_n12_r0 : Run {
    form = Literal
    literal = "Northern-breakwater"
}

lights_n13 : Body {
    form = Call
    call = lights_n13_call
}

lights_n13_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n13_a_id]
    slots = [lights_n13_children]
}

lights_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "keeper"
}

lights_n13_children : SlotFill {
    slot = "children"
    content = [lights_n13_text]
}

lights_n13_text : Body {
    form = TextRuns
    runs = lights_n13_runs
}

lights_n13_runs : TextRuns {
    runs = [lights_n13_r0]
}

lights_n13_r0 : Run {
    form = Literal
    literal = "Ingeborg-Petersen"
}

lights_n14 : Body {
    form = Call
    call = lights_n14_call
}

lights_n14_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n14_a_id]
    slots = [lights_n14_children]
}

lights_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "light"
}

lights_n14_children : SlotFill {
    slot = "children"
    content = [lights_n14_text]
}

lights_n14_text : Body {
    form = TextRuns
    runs = lights_n14_runs
}

lights_n14_runs : TextRuns {
    runs = [lights_n14_r0]
}

lights_n14_r0 : Run {
    form = Literal
    literal = "occulting-white"
}

lights_n15 : Body {
    form = Call
    call = lights_n15_call
}

lights_n15_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n15_a_id]
    slots = [lights_n15_children]
}

lights_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "range"
}

lights_n15_children : SlotFill {
    slot = "children"
    content = [lights_n15_text]
}

lights_n15_text : Body {
    form = TextRuns
    runs = lights_n15_runs
}

lights_n15_runs : TextRuns {
    runs = [lights_n15_r0]
}

lights_n15_r0 : Run {
    form = Literal
    literal = "seventeen-miles"
}

lights_n16 : Body {
    form = Element
    element = lights_n16_el
}

lights_n16_el : Element {
    id = "south"
    kind = TableRow
    children = [lights_n17, lights_n19, lights_n20, lights_n21]
}

lights_n17 : Body {
    form = Call
    call = lights_n17_call
}

lights_n17_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n17_a_id]
    slots = [lights_n17_children]
}

lights_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

lights_n17_children : SlotFill {
    slot = "children"
    content = [lights_n18]
}

lights_n18 : Body {
    form = Call
    call = lights_n18_call
}

lights_n18_call : Call {
    component = ui::kit::kitTextLink
    arguments = [lights_n18_a_id, lights_n18_a_href]
    slots = [lights_n18_children]
}

lights_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "link"
}

lights_n18_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "#site.main.title"
}

lights_n18_children : SlotFill {
    slot = "children"
    content = [lights_n18_text]
}

lights_n18_text : Body {
    form = TextRuns
    runs = lights_n18_runs
}

lights_n18_runs : TextRuns {
    runs = [lights_n18_r0]
}

lights_n18_r0 : Run {
    form = Literal
    literal = "Southern-breakwater"
}

lights_n19 : Body {
    form = Call
    call = lights_n19_call
}

lights_n19_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n19_a_id]
    slots = [lights_n19_children]
}

lights_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "keeper"
}

lights_n19_children : SlotFill {
    slot = "children"
    content = [lights_n19_text]
}

lights_n19_text : Body {
    form = TextRuns
    runs = lights_n19_runs
}

lights_n19_runs : TextRuns {
    runs = [lights_n19_r0]
}

lights_n19_r0 : Run {
    form = Literal
    literal = "Hinnerk-Johansen"
}

lights_n20 : Body {
    form = Call
    call = lights_n20_call
}

lights_n20_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n20_a_id]
    slots = [lights_n20_children]
}

lights_n20_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "light"
}

lights_n20_children : SlotFill {
    slot = "children"
    content = [lights_n20_text]
}

lights_n20_text : Body {
    form = TextRuns
    runs = lights_n20_runs
}

lights_n20_runs : TextRuns {
    runs = [lights_n20_r0]
}

lights_n20_r0 : Run {
    form = Literal
    literal = "flashing-red"
}

lights_n21 : Body {
    form = Call
    call = lights_n21_call
}

lights_n21_call : Call {
    component = ui::kit::kitTableCell
    arguments = [lights_n21_a_id]
    slots = [lights_n21_children]
}

lights_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "range"
}

lights_n21_children : SlotFill {
    slot = "children"
    content = [lights_n21_text]
}

lights_n21_text : Body {
    form = TextRuns
    runs = lights_n21_runs
}

lights_n21_runs : TextRuns {
    runs = [lights_n21_r0]
}

lights_n21_r0 : Run {
    form = Literal
    literal = "eleven-miles"
}
