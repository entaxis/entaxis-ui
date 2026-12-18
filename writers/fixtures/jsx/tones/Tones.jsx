---
summary: The instances of a collection, each with its state as a badge whose tone its mapping gives, any other state neutral; and a badge whose state is known when the page is built.
args:
  collection: Text = "tickets"
---
<Stack id="tones">
  <Heading id="title">States</Heading>
  <Badge id="fixed" tone="Closed" tones="Absent=warn, Open=ok, Closed=error, *=neutral">Closed</Badge>
  <Query source="toneInstances" collection={collection} as="list">
    <Collection id="instances" label="Instances">
      <Each of={list.data} as="instance">
        <Inline id="row" key={instance.name}>
          <Paragraph id="name">{instance.name}</Paragraph>
          <Badge id="state" tone={instance.state} tones="Absent=warn, Open=ok, Closed=error, *=neutral">{instance.state}</Badge>
        </Inline>
      </Each>
    </Collection>
  </Query>
</Stack>
