---
summary: A labelled collection of chips, such as names or badges, that wrap in a row; each child is one entry in reading order.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-chips" label={label}>{children}</Column>
