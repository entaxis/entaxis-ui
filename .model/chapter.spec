spec 0.1

# The tutorial chapter card of the reviewed record records/chapter/chapter.json
# (schema entaxis:ui/1, symbol ChapterLink, root open) as IR instances: the
# definition, before a chapter is supplied. The bindings and their
# dependencies are those of records/chapter/source-map.json; each reads a
# text field of the chapter card (fixtures/entaxis-ui-chapter-jsx.spec
# ChapterCard). They are the library's own instances, as 0.6.x
# `eui_chapter_definition` is one of the package entaxis-ui, so they belong
# to the IR's package, beside the kit's theme of theme.spec.

package ui

chapterModule : Module {
    components = [chapterLink]
    routes = [chapterRoute]
}

chapterRoute : Route {
    name = "chapter"
}

chapterLink : Component {
    symbol = "ChapterLink"
    parameters = [chapterCard]
    body = openBody
}

chapterCard : Parameter {
    name = "c"
    valueType = "ChapterCard"
}

openBody : Body {
    form = Element
    element = open
}

open : Element {
    id = "open"
    kind = Link
    destination = openDestination
    semantics = openSemantics
    children = [bodyBody]
}

openDestination : Destination {
    route = chapterRoute
    argument = chapterId
}

openSemantics : Semantics {
    label = titleRuns
}

chapterId : Binding {
    expression = "c.id"
    resultType = "Text"
    dependencies = ["c.id"]
}

bodyBody : Body {
    form = Element
    element = body
}

body : Element {
    id = "body"
    kind = Column
    layout = bodyLayout
    children = [numberBody, titleBody, leadBody, minutesBody]
}

bodyLayout : Layout {
    width = fill
    gap = smallSpace
    padding = largeSpace
}

fill : Size {
    kind = Fill
}

smallSpace : Length {
    token = spaceSm
}

largeSpace : Length {
    token = spaceLg
}

spaceSm : Token {
    name = "space.sm"
    kind = Spacing
}

spaceLg : Token {
    name = "space.lg"
    kind = Spacing
}

numberBody : Body {
    form = Element
    element = number
}

number : Element {
    id = "number"
    kind = Text
    text = numberRuns
    appearance = labelText
}

numberRuns : TextRuns {
    runs = [numberRun]
}

numberRun : Run {
    form = Binding
    binding = chapterNumber
}

chapterNumber : Binding {
    expression = "c.number"
    resultType = "Text"
    dependencies = ["c.number"]
}

labelText : Appearance {
    variant = labelVariantRuns
}

labelVariantRuns : TextRuns {
    runs = [labelVariantRun]
}

labelVariantRun : Run {
    form = Literal
    literal = "label"
}

titleBody : Body {
    form = Element
    element = title
}

title : Element {
    id = "title"
    kind = Text
    text = titleRuns
    appearance = titleText
}

titleRuns : TextRuns {
    runs = [titleRun]
}

titleRun : Run {
    form = Binding
    binding = chapterTitle
}

chapterTitle : Binding {
    expression = "c.title"
    resultType = "Text"
    dependencies = ["c.title"]
}

titleText : Appearance {
    variant = titleVariantRuns
}

titleVariantRuns : TextRuns {
    runs = [titleVariantRun]
}

titleVariantRun : Run {
    form = Literal
    literal = "title"
}

leadBody : Body {
    form = Element
    element = lead
}

lead : Element {
    id = "lead"
    kind = Text
    text = leadRuns
    appearance = bodyText
}

leadRuns : TextRuns {
    runs = [leadRun]
}

leadRun : Run {
    form = Binding
    binding = chapterLead
}

chapterLead : Binding {
    expression = "c.lead"
    resultType = "Text"
    dependencies = ["c.lead"]
}

bodyText : Appearance {
    variant = bodyVariantRuns
}

bodyVariantRuns : TextRuns {
    runs = [bodyVariantRun]
}

bodyVariantRun : Run {
    form = Literal
    literal = "body"
}

minutesBody : Body {
    form = Element
    element = minutes
}

minutes : Element {
    id = "minutes"
    kind = Text
    text = minutesRuns
    appearance = secondaryText
}

minutesRuns : TextRuns {
    runs = [minutesRun]
}

minutesRun : Run {
    form = Binding
    binding = chapterMinutes
}

chapterMinutes : Binding {
    expression = "c.minutes"
    resultType = "Text"
    dependencies = ["c.minutes"]
}

secondaryText : Appearance {
    variant = secondaryVariantRuns
}

secondaryVariantRuns : TextRuns {
    runs = [secondaryVariantRun]
}

secondaryVariantRun : Run {
    form = Literal
    literal = "secondary"
}
