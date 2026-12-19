---
summary: A path that names no field of its record type; the reader refuses it at the path.
args:
  gaps: List<gov::Gap>
---
<Stack id="list">
  <Each of={gaps} as="g">
    <Paragraph id="gap" key={g.id}>{g.titel}</Paragraph>
  </Each>
</Stack>
