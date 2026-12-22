spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# Several views of which one shows; the View a link of the page names by its anchor, itself or something in it, and the first while no link has named one. It needs no script. Its children are View components.
kitViews : Component {
    symbol = "Views"
    parameters = [kitViews_p_id]
    slots = [kitViews_s_children]
    body = kitViews_n0
}

kitViews_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitViews_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitViews_n0 : Body {
    form = Element
    element = kitViews_n0_el
}

kitViews_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitViews_n0_id
    appearance = kitViews_n0_app
    semantics = kitViews_n0_sem
    children = [kitViews_n1]
}

kitViews_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitViews_n0_app : Appearance {
    variant = kitViews_n0_variant
}

kitViews_n0_variant : TextRuns {
    runs = [kitViews_n0_variant_r0]
}

kitViews_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-views"
}

kitViews_n0_sem : Semantics {
    role = Group
}

kitViews_n1 : Body {
    form = SlotRef
    slot = kitViews_n1_slot
}

kitViews_n1_slot : SlotRef {
    name = "children"
}
