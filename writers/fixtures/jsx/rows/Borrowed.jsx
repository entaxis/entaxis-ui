---
summary: The loans of a synthetic library as rows; each shows its title, its reader and its state, and opens to its identifier and its note.
args:
  loans: List<library::Loan>
---
<SiteShell id="site">
  <PageMain id="body">
    <Heading id="title">Borrowed books</Heading>
    <Panel id="loans">
      <RowList id="rows" label="Loans">
        <Each of={loans} as="l">
          <OpenRow id="loan" key={l.id}>
            <RowHead id="head">
              <Paragraph id="title">{l.title}</Paragraph>
              <Paragraph id="reader">{l.reader}</Paragraph>
              <Badge id="state" tone={l.state} tones="Late=error, Due=warn, *=ok">{l.state}</Badge>
            </RowHead>
            <Paragraph id="name">Kept as {l.id}</Paragraph>
            <If test={l.note != ""}>
              <Paragraph id="note">{l.note}</Paragraph>
            </If>
          </OpenRow>
        </Each>
      </RowList>
      <Disclosure id="help" label="How a loan ends" opened={true}>
        <Paragraph id="back">The reader brings the book back to the desk.</Paragraph>
      </Disclosure>
    </Panel>
  </PageMain>
</SiteShell>
