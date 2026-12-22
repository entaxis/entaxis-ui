spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# The frame of a page of a site, a PageHeader over the whole width that holds the Brand, a PageNav of TextLinks, the one to the page itself underlined, and what stands at its end; then the PageMain and the PageFooter in a centered column. Its panels rule off their PanelHeader and their PanelFooter.
kitSiteShell : Component {
    symbol = "SiteShell"
    parameters = [kitSiteShell_p_id]
    slots = [kitSiteShell_s_children]
    body = kitSiteShell_n0
}

kitSiteShell_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitSiteShell_s_children : SlotDecl {
    name = "children"
    content = Block
}

kitSiteShell_n0 : Body {
    form = Element
    element = kitSiteShell_n0_el
}

kitSiteShell_n0_el : Element {
    id = "n0"
    kind = Column
    anchor = kitSiteShell_n0_id
    appearance = kitSiteShell_n0_app
    semantics = kitSiteShell_n0_sem
    children = [kitSiteShell_n1]
}

kitSiteShell_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitSiteShell_n0_app : Appearance {
    variant = kitSiteShell_n0_variant
}

kitSiteShell_n0_variant : TextRuns {
    runs = [kitSiteShell_n0_variant_r0]
}

kitSiteShell_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-site"
}

kitSiteShell_n0_sem : Semantics {
    role = Group
}

kitSiteShell_n1 : Body {
    form = SlotRef
    slot = kitSiteShell_n1_slot
}

kitSiteShell_n1_slot : SlotRef {
    name = "children"
}
