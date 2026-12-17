---
summary: One section under the title its caller passes as a plain text.
args:
  title: Text
---
<Card id="section">
  <Subheading id="title">{title}</Subheading>
  <Collection id="items" label={title}>
    <Paragraph id="empty">Nothing to show</Paragraph>
  </Collection>
</Card>
