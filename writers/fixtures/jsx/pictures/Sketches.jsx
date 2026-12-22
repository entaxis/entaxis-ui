---
summary: Pictures a screen shows by naming a resource of the model; one named by its label, one as decoration beside the text it illustrates, and one in each row of a repetition.
args:
  shapes: List<gallery::Shape>
---
<Stack id="pictures">
  <Image id="mark" source="gallery::mark" label="A ring"/>
  <Inline id="line">
    <Image id="ornament" source="gallery::mark" decorative={true} variant="kit-icon"/>
    <Paragraph id="text">Rings</Paragraph>
  </Inline>
  <Each of={shapes} as="s">
    <Row key={s.id} id="shape">
      <Image id="icon" source="gallery::tile" decorative={true} variant="kit-icon"/>
      <Paragraph id="name">{s.name}</Paragraph>
    </Row>
  </Each>
</Stack>
