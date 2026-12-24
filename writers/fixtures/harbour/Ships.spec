spec 0.1

package harbour

use ui::{Argument, Body, Call, Component, Element, Run, Semantics, SlotFill, TextRuns}

# The figures of a synthetic harbour, one of them a word that is longer than its place.
ships : Component {
    symbol = "Ships"
    body = ships_n0
}

ships_n0 : Body {
    form = Call
    call = ships_n0_call
}

ships_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [ships_n0_a_id]
    slots = [ships_n0_children]
}

ships_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "site"
}

ships_n0_children : SlotFill {
    slot = "children"
    content = [ships_n1]
}

ships_n1 : Body {
    form = Element
    element = ships_n1_el
}

ships_n1_el : Element {
    id = "main"
    kind = Column
    semantics = ships_n1_sem
    children = [ships_n2, ships_n3]
}

ships_n1_sem : Semantics {
    role = Main
}

ships_n2 : Body {
    form = Call
    call = ships_n2_call
}

ships_n2_call : Call {
    component = ui::kit::kitHeading
    arguments = [ships_n2_a_id]
    slots = [ships_n2_children]
}

ships_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

ships_n2_children : SlotFill {
    slot = "children"
    content = [ships_n2_text]
}

ships_n2_text : Body {
    form = TextRuns
    runs = ships_n2_runs
}

ships_n2_runs : TextRuns {
    runs = [ships_n2_r0]
}

ships_n2_r0 : Run {
    form = Literal
    literal = "Harbour"
}

ships_n3 : Body {
    form = Call
    call = ships_n3_call
}

ships_n3_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [ships_n3_a_id]
    slots = [ships_n3_children]
}

ships_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "figures"
}

ships_n3_children : SlotFill {
    slot = "children"
    content = [ships_n4, ships_n7, ships_n10, ships_n13]
}

ships_n4 : Body {
    form = Call
    call = ships_n4_call
}

ships_n4_call : Call {
    component = ui::kit::kitKpi
    arguments = [ships_n4_a_id]
    slots = [ships_n4_children]
}

ships_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "ships"
}

ships_n4_children : SlotFill {
    slot = "children"
    content = [ships_n5, ships_n6]
}

ships_n5 : Body {
    form = Call
    call = ships_n5_call
}

ships_n5_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [ships_n5_a_id]
    slots = [ships_n5_children]
}

ships_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

ships_n5_children : SlotFill {
    slot = "children"
    content = [ships_n5_text]
}

ships_n5_text : Body {
    form = TextRuns
    runs = ships_n5_runs
}

ships_n5_runs : TextRuns {
    runs = [ships_n5_r0]
}

ships_n5_r0 : Run {
    form = Literal
    literal = "Schooner-Wilhelmshaven"
}

ships_n6 : Body {
    form = Call
    call = ships_n6_call
}

ships_n6_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [ships_n6_a_id]
    slots = [ships_n6_children]
}

ships_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

ships_n6_children : SlotFill {
    slot = "children"
    content = [ships_n6_text]
}

ships_n6_text : Body {
    form = TextRuns
    runs = ships_n6_runs
}

ships_n6_runs : TextRuns {
    runs = [ships_n6_r0]
}

ships_n6_r0 : Run {
    form = Literal
    literal = "Next ship"
}

ships_n7 : Body {
    form = Call
    call = ships_n7_call
}

ships_n7_call : Call {
    component = ui::kit::kitKpi
    arguments = [ships_n7_a_id]
    slots = [ships_n7_children]
}

ships_n7_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "berths"
}

ships_n7_children : SlotFill {
    slot = "children"
    content = [ships_n8, ships_n9]
}

ships_n8 : Body {
    form = Call
    call = ships_n8_call
}

ships_n8_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [ships_n8_a_id]
    slots = [ships_n8_children]
}

ships_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

ships_n8_children : SlotFill {
    slot = "children"
    content = [ships_n8_text]
}

ships_n8_text : Body {
    form = TextRuns
    runs = ships_n8_runs
}

ships_n8_runs : TextRuns {
    runs = [ships_n8_r0]
}

ships_n8_r0 : Run {
    form = Literal
    literal = "12"
}

ships_n9 : Body {
    form = Call
    call = ships_n9_call
}

ships_n9_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [ships_n9_a_id]
    slots = [ships_n9_children]
}

ships_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

ships_n9_children : SlotFill {
    slot = "children"
    content = [ships_n9_text]
}

ships_n9_text : Body {
    form = TextRuns
    runs = ships_n9_runs
}

ships_n9_runs : TextRuns {
    runs = [ships_n9_r0]
}

ships_n9_r0 : Run {
    form = Literal
    literal = "Free berths"
}

ships_n10 : Body {
    form = Call
    call = ships_n10_call
}

ships_n10_call : Call {
    component = ui::kit::kitKpi
    arguments = [ships_n10_a_id]
    slots = [ships_n10_children]
}

ships_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "crews"
}

ships_n10_children : SlotFill {
    slot = "children"
    content = [ships_n11, ships_n12]
}

ships_n11 : Body {
    form = Call
    call = ships_n11_call
}

ships_n11_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [ships_n11_a_id]
    slots = [ships_n11_children]
}

ships_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

ships_n11_children : SlotFill {
    slot = "children"
    content = [ships_n11_text]
}

ships_n11_text : Body {
    form = TextRuns
    runs = ships_n11_runs
}

ships_n11_runs : TextRuns {
    runs = [ships_n11_r0]
}

ships_n11_r0 : Run {
    form = Literal
    literal = "7"
}

ships_n12 : Body {
    form = Call
    call = ships_n12_call
}

ships_n12_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [ships_n12_a_id]
    slots = [ships_n12_children]
}

ships_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

ships_n12_children : SlotFill {
    slot = "children"
    content = [ships_n12_text]
}

ships_n12_text : Body {
    form = TextRuns
    runs = ships_n12_runs
}

ships_n12_runs : TextRuns {
    runs = [ships_n12_r0]
}

ships_n12_r0 : Run {
    form = Literal
    literal = "Crews"
}

ships_n13 : Body {
    form = Call
    call = ships_n13_call
}

ships_n13_call : Call {
    component = ui::kit::kitKpi
    arguments = [ships_n13_a_id]
    slots = [ships_n13_children]
}

ships_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lamps"
}

ships_n13_children : SlotFill {
    slot = "children"
    content = [ships_n14, ships_n15]
}

ships_n14 : Body {
    form = Call
    call = ships_n14_call
}

ships_n14_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [ships_n14_a_id]
    slots = [ships_n14_children]
}

ships_n14_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "value"
}

ships_n14_children : SlotFill {
    slot = "children"
    content = [ships_n14_text]
}

ships_n14_text : Body {
    form = TextRuns
    runs = ships_n14_runs
}

ships_n14_runs : TextRuns {
    runs = [ships_n14_r0]
}

ships_n14_r0 : Run {
    form = Literal
    literal = "3"
}

ships_n15 : Body {
    form = Call
    call = ships_n15_call
}

ships_n15_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [ships_n15_a_id]
    slots = [ships_n15_children]
}

ships_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "label"
}

ships_n15_children : SlotFill {
    slot = "children"
    content = [ships_n15_text]
}

ships_n15_text : Body {
    form = TextRuns
    runs = ships_n15_runs
}

ships_n15_runs : TextRuns {
    runs = [ships_n15_r0]
}

ships_n15_r0 : Run {
    form = Literal
    literal = "Lamps"
}
