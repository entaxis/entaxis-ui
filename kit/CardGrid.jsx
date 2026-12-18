---
summary: A labelled collection of cards in columns, as many as the width holds and one on a narrow screen; each child is one entry in reading order.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-card-grid" label={label}>{children}</Column>
