---
summary: Each child is one entry in reading order. An empty collection remains addressable.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-collection" label={label}>{children}</Column>
