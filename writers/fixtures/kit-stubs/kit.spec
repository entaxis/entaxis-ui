spec 0.1

# Check stubs, not reader output: the instance names the reader gives the
# kit components of kit/ (kit<Name>), so the expected units of
# writers/fixtures/console check. The kit's own units come from the reader
# once it reads kit/*.jsx (records/console-design.md IR-8); these stubs
# carry no parameter, slot or element of the kit.
use ui::{Body, Component, SlotRef}

kitAccessNotice : Component {
    symbol = "AccessNotice"
    body = kitStubBody
}

kitBadge : Component {
    symbol = "Badge"
    body = kitStubBody
}

kitCard : Component {
    symbol = "Card"
    body = kitStubBody
}

kitCheckbox : Component {
    symbol = "Checkbox"
    body = kitStubBody
}

kitChoice : Component {
    symbol = "Choice"
    body = kitStubBody
}

kitCollection : Component {
    symbol = "Collection"
    body = kitStubBody
}

kitHeading : Component {
    symbol = "Heading"
    body = kitStubBody
}

kitInline : Component {
    symbol = "Inline"
    body = kitStubBody
}

kitNaturalField : Component {
    symbol = "NaturalField"
    body = kitStubBody
}

kitOption : Component {
    symbol = "Option"
    body = kitStubBody
}

kitParagraph : Component {
    symbol = "Paragraph"
    body = kitStubBody
}

kitStack : Component {
    symbol = "Stack"
    body = kitStubBody
}

kitSubheading : Component {
    symbol = "Subheading"
    body = kitStubBody
}

kitSubmitButton : Component {
    symbol = "SubmitButton"
    body = kitStubBody
}

kitTab : Component {
    symbol = "Tab"
    body = kitStubBody
}

kitTabs : Component {
    symbol = "Tabs"
    body = kitStubBody
}

kitTextField : Component {
    symbol = "TextField"
    body = kitStubBody
}

kitStubBody : Body {
    form = SlotRef
    slot = kitStubSlot
}

kitStubSlot : SlotRef {
    name = "children"
}
