---
summary: The books of a synthetic library as rows that open, chosen by floor and by subject, with how many show.
args:
  books: List<library::Book>
---
<SiteShell id="site">
  <PageMain id="body">
    <Heading id="title">Catalogue</Heading>
    <Panel id="books">
      <Filtered id="list">
        <Filter id="floor" label="Floor" facet="floor">
          <FilterOption id="all">All · {count(books)}</FilterOption>
          <FilterOption id="lower" value="Lower">Lower · {count(books.floor, Lower)}</FilterOption>
          <FilterOption id="upper" value="Upper">Upper · {count(books.floor, Upper)}</FilterOption>
        </Filter>
        <Filter id="subject" label="Subject" facet="subject">
          <FilterOption id="all">All</FilterOption>
          <FilterOption id="maps" value="Maps">Maps</FilterOption>
          <FilterOption id="music" value="Music">Music</FilterOption>
          <FilterOption id="rivers" value="Rivers">Rivers</FilterOption>
        </Filter>
        <FilterCount id="shown" shownMessage="{shown} of {total} books">{count(books)} books</FilterCount>
        <RowList id="rows" label="Books">
          <Each of={books} as="b">
            <OpenRow id="book" key={b.id}>
              <RowHead id="head">
                <Paragraph id="title">{b.title}</Paragraph>
                <Paragraph id="name">Kept as {b.id}</Paragraph>
                <Badge id="floor" facet="floor">{b.floor}</Badge>
              </RowHead>
              <CopyButton id="copy" value={b.id}>Copy the name</CopyButton>
              <ChipRow id="subjects" label="Subjects">
                <Each of={b.subjects} as="s" keyBy="index">
                  <Badge id="subject" facet="subject">{s}</Badge>
                </Each>
              </ChipRow>
            </OpenRow>
          </Each>
        </RowList>
      </Filtered>
    </Panel>
  </PageMain>
</SiteShell>
