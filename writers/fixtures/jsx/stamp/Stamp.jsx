---
summary: A page stamped with the digest of the model it is built from, beside a value of a record of that model.
args:
  model: ui::Model
  note: notes::Note
---
<Stack id="stamp">
  <Heading id="title">{note.title}</Heading>
  <Paragraph id="digest">Built from the model {model.digest}</Paragraph>
</Stack>
