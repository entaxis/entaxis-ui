---
summary: Each child is one entry in reading order. An empty collection remains addressable and shows emptyMessage in the place of its entries, and nothing without one.
args:
  id: Text
  label: Text
  emptyMessage: Option<Text>
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-collection" label={label} emptyMessage={emptyMessage}>{children}</Column>
