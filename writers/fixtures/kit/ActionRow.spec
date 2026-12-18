spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A row of actions, such as buttons or disclosures, that wraps on a narrow screen; an opened disclosure takes the whole width of the row.
kitActionRow : Component {
    symbol = "ActionRow"
    parameters = [kitActionRow_p_id]
    slots = [kitActionRow_s_children]
    body = kitActionRow_n0
}

kitActionRow_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitActionRow_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitActionRow_n0 : Body {
    form = Element
    element = kitActionRow_n0_el
}

kitActionRow_n0_el : Element {
    id = "n0"
    kind = Row
    anchor = kitActionRow_n0_id
    appearance = kitActionRow_n0_app
    semantics = kitActionRow_n0_sem
    children = [kitActionRow_n1]
}

kitActionRow_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitActionRow_n0_app : Appearance {
    variant = kitActionRow_n0_variant
}

kitActionRow_n0_variant : TextRuns {
    runs = [kitActionRow_n0_variant_r0]
}

kitActionRow_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-actions"
}

kitActionRow_n0_sem : Semantics {
    role = Group
}

kitActionRow_n1 : Body {
    form = SlotRef
    slot = kitActionRow_n1_slot
}

kitActionRow_n1_slot : SlotRef {
    name = "children"
}
