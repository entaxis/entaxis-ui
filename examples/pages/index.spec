part tutorial;

/// The article and rich examples are typed application values. The shared composition and
/// reading order live here, before either target chooses widgets or markup.
component TutorialPage(page: tutorial-pages::Page, nav: tutorial-pages::Nav, home: Bool, groups: List<GroupKey>, example: Bool, note: Bool, outline: Bool) {
    <Column id="document" role="document" variant="">
        <Link id="skip" role="skip" variant="skip" href="#content">{nav.labels.skip}</Link>
        <Host id="toolbar" name="toolbar" label={nav.site.name} text={nav.labels.find.hint} href="index.html"/>
        <If test={home}>
            <StartPage page={page} nav={nav} groups={groups} example={example} note={note}/>
            <Else><ChapterPage nav={nav} outline={outline}/></Else>
        </If>
        <Include name="footer"/>
    </Column>
}

/// Each grid is keyed by its stable part ID. A shorter book can omit the opening example.
component StartPage(page: tutorial-pages::Page, nav: tutorial-pages::Nav, groups: List<GroupKey>, example: Bool, note: Bool) {
    <Column id="content" role="main" variant="home" layout="overview">
        <Row id="introduction" role="section" variant="hero" layout="introduction">
            <Column id="welcome" role="group" variant="hero-text">
                <Text id="title" role="heading" variant="">{page.title}</Text>
                <Column id="summary" role="paragraph" variant="tagline">
                    <Host id="lead" name="lead"/>
                </Column>
                <Column id="start" role="paragraph" variant="cta">
                    <Include name="begin"/>
                </Column>
            </Column>
            <If test={example}>
                <Column id="example" role="group" variant="hero-code">
                    <Host id="showcase" name="showcase"/>
                    <If test={note}>
                        <Column id="commentary" role="paragraph" variant="hero-note">
                            <Host id="note" name="note"/>
                        </Column>
                    </If>
                </Column>
            </If>
        </Row>
        <Column id="chapters" role="section" variant="parts">
            <Text id="parts-heading" role="subheading" variant="parts-title">{nav.labels.chapters}</Text>
            <Each of={groups} as="item"><Include name={item.id} key={item.id}/></Each>
        </Column>
        <Column id="closing" role="section" variant="home-prose prose">
            <Host id="blocks" name="blocks"/>
        </Column>
    </Column>
}

/// The same reading layout serves every chapter. The frame decides which tracks to withhold.
component ChapterPage(nav: tutorial-pages::Nav, outline: Bool) {
    <Row id="reading" role="group" variant="shell" layout="reading">
        <Column id="rail" role="complementary" variant="side" label={nav.labels.contents}>
            <Include name="contents"/>
        </Column>
        <Include name="article"/>
        <Column id="outline" role="complementary" variant="toc" label={nav.labels.on_this_page}>
            <If test={outline}><Include name="headings"/></If>
        </Column>
    </Row>
}
