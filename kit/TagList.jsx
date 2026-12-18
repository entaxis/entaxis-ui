---
summary: A labelled collection whose entries wrap in a row, such as names or badges; each child is one entry in reading order.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-tags" label={label}>{children}</Column>
