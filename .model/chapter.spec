spec 0.3

// The tutorial chapter card of the reviewed record records/chapter/chapter.json
// (schema entaxis:ui/1, symbol ChapterLink, root open) as IR instances: the
// definition, before a chapter is supplied. The bindings and their
// dependencies are those of records/chapter/source-map.json; each reads a
// text field of the chapter card (fixtures/entaxis-ui-chapter-jsx.spec
// ChapterCard). They are the library's own instances, as 0.6.x
// `eui_chapter_definition` is one of the package entaxis-ui, so they belong
// to the IR's package, beside the kit's theme of theme.spec.
package ui;

Module chapterModule {
    components: [chapterLink];
    routes: [chapterRoute];
}

Route chapterRoute {
    name: "chapter";
}

Component chapterLink {
    symbol: "ChapterLink";
    parameters: [chapterCard];
    body: openBody;
}

Parameter chapterCard {
    name: "c";
    valueType: "ChapterCard";
}

Body openBody {
    form: BodyForm.Element;
    element: open;
}

Element open {
    id: "open";
    kind: ElementKind.Link;
    destination: openDestination;
    semantics: openSemantics;
    children: [bodyBody];
}

Destination openDestination {
    route: chapterRoute;
    argument: chapterId;
}

Semantics openSemantics {
    label: titleRuns;
}

Binding chapterId {
    expression: "c.id";
    resultType: "Text";
    dependencies: ["c.id"];
}

Body bodyBody {
    form: BodyForm.Element;
    element: body;
}

Element body {
    id: "body";
    kind: ElementKind.Column;
    layout: bodyLayout;
    children: [numberBody, titleBody, leadBody, minutesBody];
}

Layout bodyLayout {
    width: fill;
    gap: smallSpace;
    padding: largeSpace;
}

Size fill {
    kind: SizeKind.Fill;
}

Length smallSpace {
    token: nightSpaceSm;
}

Length largeSpace {
    token: nightSpaceLg;
}

Body numberBody {
    form: BodyForm.Element;
    element: number;
}

Element number {
    id: "number";
    kind: ElementKind.Text;
    text: numberRuns;
    appearance: labelText;
}

TextRuns numberRuns {
    runs: [numberRun];
}

Run numberRun {
    form: RunForm.Binding;
    binding: chapterNumber;
}

Binding chapterNumber {
    expression: "c.number";
    resultType: "Text";
    dependencies: ["c.number"];
}

Appearance labelText {
    variant: labelVariantRuns;
}

TextRuns labelVariantRuns {
    runs: [labelVariantRun];
}

Run labelVariantRun {
    form: RunForm.Literal;
    literal: "label";
}

Body titleBody {
    form: BodyForm.Element;
    element: title;
}

Element title {
    id: "title";
    kind: ElementKind.Text;
    text: titleRuns;
    appearance: titleText;
}

TextRuns titleRuns {
    runs: [titleRun];
}

Run titleRun {
    form: RunForm.Binding;
    binding: chapterTitle;
}

Binding chapterTitle {
    expression: "c.title";
    resultType: "Text";
    dependencies: ["c.title"];
}

Appearance titleText {
    variant: titleVariantRuns;
}

TextRuns titleVariantRuns {
    runs: [titleVariantRun];
}

Run titleVariantRun {
    form: RunForm.Literal;
    literal: "title";
}

Body leadBody {
    form: BodyForm.Element;
    element: lead;
}

Element lead {
    id: "lead";
    kind: ElementKind.Text;
    text: leadRuns;
    appearance: bodyText;
}

TextRuns leadRuns {
    runs: [leadRun];
}

Run leadRun {
    form: RunForm.Binding;
    binding: chapterLead;
}

Binding chapterLead {
    expression: "c.lead";
    resultType: "Text";
    dependencies: ["c.lead"];
}

Appearance bodyText {
    variant: bodyVariantRuns;
}

TextRuns bodyVariantRuns {
    runs: [bodyVariantRun];
}

Run bodyVariantRun {
    form: RunForm.Literal;
    literal: "body";
}

Body minutesBody {
    form: BodyForm.Element;
    element: minutes;
}

Element minutes {
    id: "minutes";
    kind: ElementKind.Text;
    text: minutesRuns;
    appearance: secondaryText;
}

TextRuns minutesRuns {
    runs: [minutesRun];
}

Run minutesRun {
    form: RunForm.Binding;
    binding: chapterMinutes;
}

Binding chapterMinutes {
    expression: "c.minutes";
    resultType: "Text";
    dependencies: ["c.minutes"];
}

Appearance secondaryText {
    variant: secondaryVariantRuns;
}

TextRuns secondaryVariantRuns {
    runs: [secondaryVariantRun];
}

Run secondaryVariantRun {
    form: RunForm.Literal;
    literal: "secondary";
}
