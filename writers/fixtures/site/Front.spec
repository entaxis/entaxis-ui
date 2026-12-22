spec 0.1

package site

use ui::{Appearance, Argument, Binding, Body, Call, Component, Element, Parameter, Repeat, Run, Semantics, SlotFill, TextRuns}

# The front page of a synthetic site; its banner with the brand, the pages, the one shown marked, and a pill, then the key figures with their icons, two panels side by side and the foot of the page.
front : Component {
    symbol = "Front"
    parameters = [front_p_shelves]
    body = front_n0
}

front_p_shelves : Parameter {
    name = "shelves"
    valueType = "List<shelf::Shelf>"
}

front_n0 : Body {
    form = Call
    call = front_n0_call
}

front_n0_call : Call {
    component = ui::kit::kitSiteShell
    arguments = [front_n0_a_id]
    slots = [front_n0_children]
}

front_n0_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "front"
}

front_n0_children : SlotFill {
    slot = "children"
    content = [front_n1, front_n9, front_n41]
}

front_n1 : Body {
    form = Call
    call = front_n1_call
}

front_n1_call : Call {
    component = ui::kit::kitPageHeader
    arguments = [front_n1_a_id]
    slots = [front_n1_children]
}

front_n1_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "top"
}

front_n1_children : SlotFill {
    slot = "children"
    content = [front_n2, front_n3, front_n6]
}

front_n2 : Body {
    form = Call
    call = front_n2_call
}

front_n2_call : Call {
    component = ui::kit::kitBrand
    arguments = [front_n2_a_id]
    slots = [front_n2_children]
}

front_n2_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "brand"
}

front_n2_children : SlotFill {
    slot = "children"
    content = [front_n2_text]
}

front_n2_text : Body {
    form = TextRuns
    runs = front_n2_runs
}

front_n2_runs : TextRuns {
    runs = [front_n2_r0]
}

front_n2_r0 : Run {
    form = Literal
    literal = "Library"
}

front_n3 : Body {
    form = Call
    call = front_n3_call
}

front_n3_call : Call {
    component = ui::kit::kitPageNav
    arguments = [front_n3_a_id, front_n3_a_label]
    slots = [front_n3_children]
}

front_n3_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "nav"
}

front_n3_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Site"
}

front_n3_children : SlotFill {
    slot = "children"
    content = [front_n4, front_n5]
}

front_n4 : Body {
    form = Call
    call = front_n4_call
}

front_n4_call : Call {
    component = ui::kit::kitTextLink
    arguments = [front_n4_a_id, front_n4_a_href]
    slots = [front_n4_children]
}

front_n4_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "front"
}

front_n4_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "site.html"
}

front_n4_children : SlotFill {
    slot = "children"
    content = [front_n4_text]
}

front_n4_text : Body {
    form = TextRuns
    runs = front_n4_runs
}

front_n4_runs : TextRuns {
    runs = [front_n4_r0]
}

front_n4_r0 : Run {
    form = Literal
    literal = "Overview"
}

front_n5 : Body {
    form = Call
    call = front_n5_call
}

front_n5_call : Call {
    component = ui::kit::kitTextLink
    arguments = [front_n5_a_id, front_n5_a_href]
    slots = [front_n5_children]
}

front_n5_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shelves"
}

front_n5_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "site.html#front.body.parts.shelves"
}

front_n5_children : SlotFill {
    slot = "children"
    content = [front_n5_text]
}

front_n5_text : Body {
    form = TextRuns
    runs = front_n5_runs
}

front_n5_runs : TextRuns {
    runs = [front_n5_r0]
}

front_n5_r0 : Run {
    form = Literal
    literal = "Shelves"
}

front_n6 : Body {
    form = Call
    call = front_n6_call
}

front_n6_call : Call {
    component = ui::kit::kitPill
    arguments = [front_n6_a_id]
    slots = [front_n6_children]
}

front_n6_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "access"
}

front_n6_children : SlotFill {
    slot = "children"
    content = [front_n7, front_n8]
}

front_n7 : Body {
    form = Element
    element = front_n7_el
}

front_n7_el : Element {
    id = "icon"
    kind = Image
    source = shelf::lock
    appearance = front_n7_app
    semantics = front_n7_sem
}

front_n7_app : Appearance {
    variant = front_n7_variant
}

front_n7_variant : TextRuns {
    runs = [front_n7_variant_r0]
}

front_n7_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

front_n7_sem : Semantics {
    decorative = true
}

front_n8 : Body {
    form = Call
    call = front_n8_call
}

front_n8_call : Call {
    component = ui::kit::kitParagraph
    arguments = [front_n8_a_id]
    slots = [front_n8_children]
}

front_n8_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

front_n8_children : SlotFill {
    slot = "children"
    content = [front_n8_text]
}

front_n8_text : Body {
    form = TextRuns
    runs = front_n8_runs
}

front_n8_runs : TextRuns {
    runs = [front_n8_r0]
}

front_n8_r0 : Run {
    form = Literal
    literal = "Private"
}

front_n9 : Body {
    form = Call
    call = front_n9_call
}

front_n9_call : Call {
    component = ui::kit::kitPageMain
    arguments = [front_n9_a_id]
    slots = [front_n9_children]
}

front_n9_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "body"
}

front_n9_children : SlotFill {
    slot = "children"
    content = [front_n10, front_n11, front_n23]
}

front_n10 : Body {
    form = Call
    call = front_n10_call
}

front_n10_call : Call {
    component = ui::kit::kitHeading
    arguments = [front_n10_a_id]
    slots = [front_n10_children]
}

front_n10_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

front_n10_children : SlotFill {
    slot = "children"
    content = [front_n10_text]
}

front_n10_text : Body {
    form = TextRuns
    runs = front_n10_runs
}

front_n10_runs : TextRuns {
    runs = [front_n10_r0]
}

front_n10_r0 : Run {
    form = Literal
    literal = "Overview"
}

front_n11 : Body {
    form = Call
    call = front_n11_call
}

front_n11_call : Call {
    component = ui::kit::kitKpiRow
    arguments = [front_n11_a_id]
    slots = [front_n11_children]
}

front_n11_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "figures"
}

front_n11_children : SlotFill {
    slot = "children"
    content = [front_n12, front_n18]
}

front_n12 : Body {
    form = Call
    call = front_n12_call
}

front_n12_call : Call {
    component = ui::kit::kitKpi
    arguments = [front_n12_a_id]
    slots = [front_n12_children]
}

front_n12_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shelves"
}

front_n12_children : SlotFill {
    slot = "children"
    content = [front_n13, front_n16, front_n17]
}

front_n13 : Body {
    form = Call
    call = front_n13_call
}

front_n13_call : Call {
    component = ui::kit::kitKpiHead
    arguments = [front_n13_a_id]
    slots = [front_n13_children]
}

front_n13_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

front_n13_children : SlotFill {
    slot = "children"
    content = [front_n14, front_n15]
}

front_n14 : Body {
    form = Element
    element = front_n14_el
}

front_n14_el : Element {
    id = "icon"
    kind = Image
    source = shelf::books
    appearance = front_n14_app
    semantics = front_n14_sem
}

front_n14_app : Appearance {
    variant = front_n14_variant
}

front_n14_variant : TextRuns {
    runs = [front_n14_variant_r0]
}

front_n14_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

front_n14_sem : Semantics {
    decorative = true
}

front_n15 : Body {
    form = Call
    call = front_n15_call
}

front_n15_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [front_n15_a_id]
    slots = [front_n15_children]
}

front_n15_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

front_n15_children : SlotFill {
    slot = "children"
    content = [front_n15_text]
}

front_n15_text : Body {
    form = TextRuns
    runs = front_n15_runs
}

front_n15_runs : TextRuns {
    runs = [front_n15_r0]
}

front_n15_r0 : Run {
    form = Literal
    literal = "Shelves"
}

front_n16 : Body {
    form = Call
    call = front_n16_call
}

front_n16_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [front_n16_a_id]
    slots = [front_n16_children]
}

front_n16_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "n"
}

front_n16_children : SlotFill {
    slot = "children"
    content = [front_n16_text]
}

front_n16_text : Body {
    form = TextRuns
    runs = front_n16_runs
}

front_n16_runs : TextRuns {
    runs = [front_n16_r0]
}

front_n16_r0 : Run {
    form = Binding
    binding = front_n16_r0_v
}

front_n16_r0_v : Binding {
    expression = "count(shelves)"
    dependencies = ["shelves"]
}

front_n17 : Body {
    form = Call
    call = front_n17_call
}

front_n17_call : Call {
    component = ui::kit::kitKpiTrend
    arguments = [front_n17_a_id]
    slots = [front_n17_children]
}

front_n17_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

front_n17_children : SlotFill {
    slot = "children"
    content = [front_n17_text]
}

front_n17_text : Body {
    form = TextRuns
    runs = front_n17_runs
}

front_n17_runs : TextRuns {
    runs = [front_n17_r0, front_n17_r1]
}

front_n17_r0 : Run {
    form = Binding
    binding = front_n17_r0_v
}

front_n17_r0_v : Binding {
    expression = "count(shelves.floor, Upper)"
    dependencies = ["shelves.floor"]
}

front_n17_r1 : Run {
    form = Literal
    literal = " on the upper floor"
}

front_n18 : Body {
    form = Call
    call = front_n18_call
}

front_n18_call : Call {
    component = ui::kit::kitKpi
    arguments = [front_n18_a_id]
    slots = [front_n18_children]
}

front_n18_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "lower"
}

front_n18_children : SlotFill {
    slot = "children"
    content = [front_n19, front_n22]
}

front_n19 : Body {
    form = Call
    call = front_n19_call
}

front_n19_call : Call {
    component = ui::kit::kitKpiHead
    arguments = [front_n19_a_id]
    slots = [front_n19_children]
}

front_n19_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

front_n19_children : SlotFill {
    slot = "children"
    content = [front_n20, front_n21]
}

front_n20 : Body {
    form = Element
    element = front_n20_el
}

front_n20_el : Element {
    id = "icon"
    kind = Image
    source = shelf::books
    appearance = front_n20_app
    semantics = front_n20_sem
}

front_n20_app : Appearance {
    variant = front_n20_variant
}

front_n20_variant : TextRuns {
    runs = [front_n20_variant_r0]
}

front_n20_variant_r0 : Run {
    form = Literal
    literal = "kit-icon"
}

front_n20_sem : Semantics {
    decorative = true
}

front_n21 : Body {
    form = Call
    call = front_n21_call
}

front_n21_call : Call {
    component = ui::kit::kitKpiLabel
    arguments = [front_n21_a_id]
    slots = [front_n21_children]
}

front_n21_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

front_n21_children : SlotFill {
    slot = "children"
    content = [front_n21_text]
}

front_n21_text : Body {
    form = TextRuns
    runs = front_n21_runs
}

front_n21_runs : TextRuns {
    runs = [front_n21_r0]
}

front_n21_r0 : Run {
    form = Literal
    literal = "On the lower floor"
}

front_n22 : Body {
    form = Call
    call = front_n22_call
}

front_n22_call : Call {
    component = ui::kit::kitKpiValue
    arguments = [front_n22_a_id]
    slots = [front_n22_children]
}

front_n22_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "n"
}

front_n22_children : SlotFill {
    slot = "children"
    content = [front_n22_text]
}

front_n22_text : Body {
    form = TextRuns
    runs = front_n22_runs
}

front_n22_runs : TextRuns {
    runs = [front_n22_r0]
}

front_n22_r0 : Run {
    form = Binding
    binding = front_n22_r0_v
}

front_n22_r0_v : Binding {
    expression = "count(shelves.floor, Lower)"
    dependencies = ["shelves.floor"]
}

front_n23 : Body {
    form = Call
    call = front_n23_call
}

front_n23_call : Call {
    component = ui::kit::kitSplit
    arguments = [front_n23_a_id]
    slots = [front_n23_children]
}

front_n23_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "parts"
}

front_n23_children : SlotFill {
    slot = "children"
    content = [front_n24, front_n37]
}

front_n24 : Body {
    form = Call
    call = front_n24_call
}

front_n24_call : Call {
    component = ui::kit::kitPanel
    arguments = [front_n24_a_id]
    slots = [front_n24_children]
}

front_n24_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shelves"
}

front_n24_children : SlotFill {
    slot = "children"
    content = [front_n25, front_n28, front_n34]
}

front_n25 : Body {
    form = Call
    call = front_n25_call
}

front_n25_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [front_n25_a_id]
    slots = [front_n25_children]
}

front_n25_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

front_n25_children : SlotFill {
    slot = "children"
    content = [front_n26, front_n27]
}

front_n26 : Body {
    form = Call
    call = front_n26_call
}

front_n26_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [front_n26_a_id, front_n26_a_level]
    slots = [front_n26_children]
}

front_n26_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

front_n26_a_level : Argument {
    parameter = "level"
    form = Binding
    value = front_n26_a_level_v
}

front_n26_a_level_v : Binding {
    expression = "2"
}

front_n26_children : SlotFill {
    slot = "children"
    content = [front_n26_text]
}

front_n26_text : Body {
    form = TextRuns
    runs = front_n26_runs
}

front_n26_runs : TextRuns {
    runs = [front_n26_r0]
}

front_n26_r0 : Run {
    form = Literal
    literal = "Shelves"
}

front_n27 : Body {
    form = Call
    call = front_n27_call
}

front_n27_call : Call {
    component = ui::kit::kitTextLink
    arguments = [front_n27_a_id, front_n27_a_href]
    slots = [front_n27_children]
}

front_n27_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "all"
}

front_n27_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "site.html"
}

front_n27_children : SlotFill {
    slot = "children"
    content = [front_n27_text]
}

front_n27_text : Body {
    form = TextRuns
    runs = front_n27_runs
}

front_n27_runs : TextRuns {
    runs = [front_n27_r0]
}

front_n27_r0 : Run {
    form = Literal
    literal = "View all"
}

front_n28 : Body {
    form = Call
    call = front_n28_call
}

front_n28_call : Call {
    component = ui::kit::kitFieldTable
    arguments = [front_n28_a_id, front_n28_a_label]
    slots = [front_n28_children]
}

front_n28_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "rows"
}

front_n28_a_label : Argument {
    parameter = "label"
    form = Literal
    literal = "Shelves"
}

front_n28_children : SlotFill {
    slot = "children"
    content = [front_n29]
}

front_n29 : Body {
    form = Repeat
    repeat = front_n29_repeat
}

front_n29_repeat : Repeat {
    collection = front_n29_of
    item = "s"
    key = front_n30_key
    body = front_n30
}

front_n29_of : Binding {
    expression = "shelves"
    resultType = "List"
    dependencies = ["shelves"]
}

front_n30_key : Binding {
    expression = "s.id"
    dependencies = ["s.id"]
}

front_n30 : Body {
    form = Call
    call = front_n30_call
}

front_n30_call : Call {
    component = ui::kit::kitInline
    arguments = [front_n30_a_id]
    slots = [front_n30_children]
}

front_n30_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "shelf"
}

front_n30_children : SlotFill {
    slot = "children"
    content = [front_n31, front_n32, front_n33]
}

front_n31 : Body {
    form = Call
    call = front_n31_call
}

front_n31_call : Call {
    component = ui::kit::kitLabel
    arguments = [front_n31_a_id]
    slots = [front_n31_children]
}

front_n31_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "name"
}

front_n31_children : SlotFill {
    slot = "children"
    content = [front_n31_text]
}

front_n31_text : Body {
    form = TextRuns
    runs = front_n31_runs
}

front_n31_runs : TextRuns {
    runs = [front_n31_r0]
}

front_n31_r0 : Run {
    form = Binding
    binding = front_n31_r0_v
}

front_n31_r0_v : Binding {
    expression = "s.id"
    dependencies = ["s.id"]
}

front_n32 : Body {
    form = Call
    call = front_n32_call
}

front_n32_call : Call {
    component = ui::kit::kitParagraph
    arguments = [front_n32_a_id]
    slots = [front_n32_children]
}

front_n32_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "holds"
}

front_n32_children : SlotFill {
    slot = "children"
    content = [front_n32_text]
}

front_n32_text : Body {
    form = TextRuns
    runs = front_n32_runs
}

front_n32_runs : TextRuns {
    runs = [front_n32_r0]
}

front_n32_r0 : Run {
    form = Binding
    binding = front_n32_r0_v
}

front_n32_r0_v : Binding {
    expression = "s.holds"
    dependencies = ["s.holds"]
}

front_n33 : Body {
    form = Call
    call = front_n33_call
}

front_n33_call : Call {
    component = ui::kit::kitBadge
    arguments = [front_n33_a_id, front_n33_a_tone, front_n33_a_tones]
    slots = [front_n33_children]
}

front_n33_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "floor"
}

front_n33_a_tone : Argument {
    parameter = "tone"
    form = Binding
    value = front_n33_a_tone_v
}

front_n33_a_tone_v : Binding {
    expression = "s.floor"
    dependencies = ["s.floor"]
}

front_n33_a_tones : Argument {
    parameter = "tones"
    form = Literal
    literal = "Upper=ok, *=neutral"
}

front_n33_children : SlotFill {
    slot = "children"
    content = [front_n33_text]
}

front_n33_text : Body {
    form = TextRuns
    runs = front_n33_runs
}

front_n33_runs : TextRuns {
    runs = [front_n33_r0]
}

front_n33_r0 : Run {
    form = Binding
    binding = front_n33_r0_v
}

front_n33_r0_v : Binding {
    expression = "s.floor"
    dependencies = ["s.floor"]
}

front_n34 : Body {
    form = Call
    call = front_n34_call
}

front_n34_call : Call {
    component = ui::kit::kitPanelFooter
    arguments = [front_n34_a_id]
    slots = [front_n34_children]
}

front_n34_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "foot"
}

front_n34_children : SlotFill {
    slot = "children"
    content = [front_n35, front_n36]
}

front_n35 : Body {
    form = Call
    call = front_n35_call
}

front_n35_call : Call {
    component = ui::kit::kitParagraph
    arguments = [front_n35_a_id]
    slots = [front_n35_children]
}

front_n35_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

front_n35_children : SlotFill {
    slot = "children"
    content = [front_n35_text]
}

front_n35_text : Body {
    form = TextRuns
    runs = front_n35_runs
}

front_n35_runs : TextRuns {
    runs = [front_n35_r0]
}

front_n35_r0 : Run {
    form = Literal
    literal = "Counted when the page is built"
}

front_n36 : Body {
    form = Call
    call = front_n36_call
}

front_n36_call : Call {
    component = ui::kit::kitTextLink
    arguments = [front_n36_a_id, front_n36_a_href]
    slots = [front_n36_children]
}

front_n36_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "more"
}

front_n36_a_href : Argument {
    parameter = "href"
    form = Literal
    literal = "site.html"
}

front_n36_children : SlotFill {
    slot = "children"
    content = [front_n36_text]
}

front_n36_text : Body {
    form = TextRuns
    runs = front_n36_runs
}

front_n36_runs : TextRuns {
    runs = [front_n36_r0]
}

front_n36_r0 : Run {
    form = Literal
    literal = "All shelves"
}

front_n37 : Body {
    form = Call
    call = front_n37_call
}

front_n37_call : Call {
    component = ui::kit::kitPanel
    arguments = [front_n37_a_id]
    slots = [front_n37_children]
}

front_n37_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "hours"
}

front_n37_children : SlotFill {
    slot = "children"
    content = [front_n38, front_n40]
}

front_n38 : Body {
    form = Call
    call = front_n38_call
}

front_n38_call : Call {
    component = ui::kit::kitPanelHeader
    arguments = [front_n38_a_id]
    slots = [front_n38_children]
}

front_n38_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "head"
}

front_n38_children : SlotFill {
    slot = "children"
    content = [front_n39]
}

front_n39 : Body {
    form = Call
    call = front_n39_call
}

front_n39_call : Call {
    component = ui::kit::kitSectionHeading
    arguments = [front_n39_a_id, front_n39_a_level]
    slots = [front_n39_children]
}

front_n39_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "title"
}

front_n39_a_level : Argument {
    parameter = "level"
    form = Binding
    value = front_n39_a_level_v
}

front_n39_a_level_v : Binding {
    expression = "2"
}

front_n39_children : SlotFill {
    slot = "children"
    content = [front_n39_text]
}

front_n39_text : Body {
    form = TextRuns
    runs = front_n39_runs
}

front_n39_runs : TextRuns {
    runs = [front_n39_r0]
}

front_n39_r0 : Run {
    form = Literal
    literal = "Hours"
}

front_n40 : Body {
    form = Call
    call = front_n40_call
}

front_n40_call : Call {
    component = ui::kit::kitParagraph
    arguments = [front_n40_a_id]
    slots = [front_n40_children]
}

front_n40_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "text"
}

front_n40_children : SlotFill {
    slot = "children"
    content = [front_n40_text]
}

front_n40_text : Body {
    form = TextRuns
    runs = front_n40_runs
}

front_n40_runs : TextRuns {
    runs = [front_n40_r0]
}

front_n40_r0 : Run {
    form = Literal
    literal = "Open every day"
}

front_n41 : Body {
    form = Call
    call = front_n41_call
}

front_n41_call : Call {
    component = ui::kit::kitPageFooter
    arguments = [front_n41_a_id]
    slots = [front_n41_children]
}

front_n41_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "end"
}

front_n41_children : SlotFill {
    slot = "children"
    content = [front_n42]
}

front_n42 : Body {
    form = Call
    call = front_n42_call
}

front_n42_call : Call {
    component = ui::kit::kitParagraph
    arguments = [front_n42_a_id]
    slots = [front_n42_children]
}

front_n42_a_id : Argument {
    parameter = "id"
    form = Literal
    literal = "note"
}

front_n42_children : SlotFill {
    slot = "children"
    content = [front_n42_text]
}

front_n42_text : Body {
    form = TextRuns
    runs = front_n42_runs
}

front_n42_runs : TextRuns {
    runs = [front_n42_r0]
}

front_n42_r0 : Run {
    form = Literal
    literal = "A synthetic site"
}
