---
summary: Links of an authored screen; to an anchor of the page, to another page of the site, to a file the build ships beside the pages and, in a table of the model's records, from each record's row to an external address that the page's argument gives whole; and the cards of four chapters, each with one link.
args:
  issues: List<tracker::Issue>
  tracker: Text = "https://example.org/issues"
  chapter: Text
---
<Stack id="links">
  <Heading id="title">Links</Heading>
  <Stack id="local">
    <TextLink id="anchor" href="#links.issues">The issues below</TextLink>
    <TextLink id="page" href="guide/about.html">About this page</TextLink>
    <TextLink id="file" href="files/issues.csv">The issues as a file</TextLink>
  </Stack>
  <DataTable id="issues">
    <TableCaption id="caption">Issues</TableCaption>
    <TableRow id="head">
      <TableHeader id="id">Issue</TableHeader>
      <TableHeader id="title">Title</TableHeader>
    </TableRow>
    <Each of={issues} as="i">
      <TableRow id="issue" key={i.id}>
        <TableCell id="id">{i.id}</TableCell>
        <TableCell id="title">
          <ExternalLink id="link" address={tracker}>{i.title}</ExternalLink>
        </TableCell>
      </TableRow>
    </Each>
  </DataTable>
  <CardGrid id="chapters" label="Chapters">
    <Card id="first">
      <Label id="number">01</Label>
      <TextLink id="open" href="guide/about.html">What a link names</TextLink>
      <Paragraph id="lead">The text of a link says what it opens, so that a reader can decide before the page changes.</Paragraph>
      <Label id="minutes">4 min read</Label>
    </Card>
    <Card id="second">
      <Label id="number">02</Label>
      <TextLink id="open" href="#links.issues">AnUnbrokenChapterNameWithNoSpacesOrHyphensToAllowAnyOrdinaryLineBreaksAtAll</TextLink>
      <Paragraph id="lead">A name without a place to break it.</Paragraph>
      <Label id="minutes">1 min read</Label>
    </Card>
    <Card id="third">
      <Label id="number">03</Label>
      <TextLink id="open" href="#links.issues">فهم مساحة الحالات وكيفية استكشاف كل انتقال ممكن والتحقق من نتائج العمليات المختلفة</TextLink>
      <Paragraph id="lead">A name in a script that runs from right to left.</Paragraph>
      <Label id="minutes">2 min read</Label>
    </Card>
    <Card id="fourth">
      <Label id="number">04</Label>
      <TextLink id="open" href="#links.issues">{chapter}</TextLink>
      <Paragraph id="lead">A name that holds markup.</Paragraph>
      <Label id="minutes">1 min read</Label>
    </Card>
  </CardGrid>
</Stack>
