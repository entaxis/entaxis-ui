---
summary: The gaps with whether each is ready, a derived field; the reader reads the screen, and the writer refuses its page, since no evaluated state of the model reaches it.
args:
  gaps: List<gov::Gap>
---
<Stack id="ready">
  <Each of={gaps} as="g">
    <Paragraph id="gap" key={g.id}>{g.title} is ready: {g.ready}</Paragraph>
  </Each>
</Stack>
