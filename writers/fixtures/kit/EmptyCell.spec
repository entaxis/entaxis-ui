spec 0.1

package ui::kit

use ui::{Binding, Body, Component, Element, Parameter}

# A cell of a TableRow without a value, such as the one of a total row under a column that has no total.
kitEmptyCell : Component {
    symbol = "EmptyCell"
    parameters = [kitEmptyCell_p_id]
    body = kitEmptyCell_n0
}

kitEmptyCell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitEmptyCell_n0 : Body {
    form = Element
    element = kitEmptyCell_n0_el
}

kitEmptyCell_n0_el : Element {
    id = "n0"
    kind = Cell
    anchor = kitEmptyCell_n0_id
}

kitEmptyCell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}
