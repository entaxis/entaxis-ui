---
summary: Every gap with the team that reviews it, a reference a gap may leave absent; the screen asks whether it is there before it reads the name of the team through it.
args:
  gaps: List<gov::Gap>
---
<Stack id="reviews">
  <Heading id="title">Reviews</Heading>
  <Each of={gaps} as="g">
    <StatTile id="gap" key={g.id}>
      <Label id="name">{g.title}</Label>
      <If test={present(g.reviewer)}>
        <Paragraph id="reviewer">Reviewed by {g.reviewer.name}</Paragraph>
        <Else>
          <Paragraph id="unreviewed">No reviewer</Paragraph>
        </Else>
      </If>
      <If test={g.note == absent}>
        <Paragraph id="unnoted">No note</Paragraph>
      </If>
    </StatTile>
  </Each>
</Stack>
