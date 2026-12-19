---
summary: Links of an authored screen; to an anchor of the page, to another page of the site, to a file the build ships beside the pages and, in a table of the model's records, from each record's row to an external address that the page's argument gives whole.
args:
  issues: List<tracker::Issue>
  tracker: Text = "https://example.org/issues"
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
</Stack>
