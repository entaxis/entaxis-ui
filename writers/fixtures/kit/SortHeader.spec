spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter, Run, SlotDecl, SlotRef, TextRuns}

# A TableHeader by whose column the reader sorts the rows of its DataTable, a button. The first press puts the largest number or the latest time first, or the texts from A to Z; the second one turns that round, and the third one gives the order of the data. A row without a value stays last.
kitSortHeader : Component {
    symbol = "SortHeader"
    parameters = [kitSortHeader_p_id]
    slots = [kitSortHeader_s_children]
    body = kitSortHeader_n0
}

kitSortHeader_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSortHeader_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitSortHeader_n0 : Body {
    form = Element
    element = kitSortHeader_n0_el
}

kitSortHeader_n0_el : Element {
    id = "n0"
    kind = HeaderCell
    anchor = kitSortHeader_n0_id
    text = kitSortHeader_n0_runs
    sorts = true
}

kitSortHeader_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSortHeader_n0_runs : TextRuns {
    runs = [kitSortHeader_n0_r0]
}

kitSortHeader_n0_r0 : Run {
    form = SlotRef
    slot = kitSortHeader_n0_r0_slot
}

kitSortHeader_n0_r0_slot : SlotRef {
    name = "children"
}
