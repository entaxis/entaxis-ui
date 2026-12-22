---
summary: The front page of a synthetic site; its banner with the brand, the pages, the one shown marked, and a pill, then the key figures with their icons, two panels side by side and the foot of the page.
args:
  shelves: List<shelf::Shelf>
---
<SiteShell id="front">
  <PageHeader id="top">
    <Brand id="brand">Library</Brand>
    <PageNav id="nav" label="Site">
      <TextLink id="front" href="site.html">Overview</TextLink>
      <TextLink id="shelves" href="site.html#front.body.parts.shelves">Shelves</TextLink>
    </PageNav>
    <Pill id="access">
      <Image id="icon" source="shelf::lock" decorative={true} variant="kit-icon"/>
      <Paragraph id="text">Private</Paragraph>
    </Pill>
  </PageHeader>
  <PageMain id="body">
    <Heading id="title">Overview</Heading>
    <KpiRow id="figures">
      <Kpi id="shelves">
        <KpiHead id="head">
          <Image id="icon" source="shelf::books" decorative={true} variant="kit-icon"/>
          <KpiLabel id="name">Shelves</KpiLabel>
        </KpiHead>
        <KpiValue id="n">{count(shelves)}</KpiValue>
        <KpiTrend id="note">{count(shelves.floor, Upper)} on the upper floor</KpiTrend>
      </Kpi>
      <Kpi id="lower">
        <KpiHead id="head">
          <Image id="icon" source="shelf::books" decorative={true} variant="kit-icon"/>
          <KpiLabel id="name">On the lower floor</KpiLabel>
        </KpiHead>
        <KpiValue id="n">{count(shelves.floor, Lower)}</KpiValue>
      </Kpi>
    </KpiRow>
    <Split id="parts">
      <Panel id="shelves">
        <PanelHeader id="head">
          <SectionHeading id="title" level={2}>Shelves</SectionHeading>
          <TextLink id="all" href="site.html">View all</TextLink>
        </PanelHeader>
        <FieldTable id="rows" label="Shelves">
          <Each of={shelves} as="s">
            <Inline key={s.id} id="shelf">
              <Label id="name">{s.id}</Label>
              <Paragraph id="holds">{s.holds}</Paragraph>
              <Badge id="floor" tone={s.floor} tones="Upper=ok, *=neutral">{s.floor}</Badge>
            </Inline>
          </Each>
        </FieldTable>
        <PanelFooter id="foot">
          <Paragraph id="note">Counted when the page is built</Paragraph>
          <TextLink id="more" href="site.html">All shelves</TextLink>
        </PanelFooter>
      </Panel>
      <Panel id="hours">
        <PanelHeader id="head">
          <SectionHeading id="title" level={2}>Hours</SectionHeading>
        </PanelHeader>
        <Paragraph id="text">Open every day</Paragraph>
      </Panel>
    </Split>
  </PageMain>
  <PageFooter id="end">
    <Paragraph id="note">A synthetic site</Paragraph>
  </PageFooter>
</SiteShell>
