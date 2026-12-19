spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Destination, Element, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A link to a page of the site, an anchor of a page or a file the build ships beside the pages; its text is its name.
kitTextLink : Component {
    symbol = "TextLink"
    parameters = [kitTextLink_p_id, kitTextLink_p_href]
    slots = [kitTextLink_s_children]
    body = kitTextLink_n0
}

kitTextLink_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitTextLink_p_href : Parameter {
    name = "href"
    valueType = "Text"
}

kitTextLink_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitTextLink_n0 : Body {
    form = Element
    element = kitTextLink_n0_el
}

kitTextLink_n0_el : Element {
    id = "n0"
    kind = Link
    anchor = kitTextLink_n0_id
    text = kitTextLink_n0_runs
    destination = kitTextLink_n0_destination
    appearance = kitTextLink_n0_app
    semantics = kitTextLink_n0_sem
}

kitTextLink_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitTextLink_n0_runs : TextRuns {
    runs = [kitTextLink_n0_r0]
}

kitTextLink_n0_r0 : Run {
    form = SlotRef
    slot = kitTextLink_n0_r0_slot
}

kitTextLink_n0_r0_slot : SlotRef {
    name = "children"
}

kitTextLink_n0_destination : Destination {
    href = kitTextLink_n0_href
}

kitTextLink_n0_href : TextRuns {
    runs = [kitTextLink_n0_href_r0]
}

kitTextLink_n0_href_r0 : Run {
    form = Binding
    binding = kitTextLink_n0_href_r0_v
}

kitTextLink_n0_href_r0_v : Binding {
    expression = "href"
    dependencies = ["href"]
}

kitTextLink_n0_app : Appearance {
    variant = kitTextLink_n0_variant
}

kitTextLink_n0_variant : TextRuns {
    runs = [kitTextLink_n0_variant_r0]
}

kitTextLink_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-text-link"
}

kitTextLink_n0_sem : Semantics {
    role = Link
}
