---
summary: A labelled collection shown as ruled rows, such as the fields of a type; the first part of each entry stands in a column of the key measure. While it has no row it shows emptyMessage in their place, and nothing without one.
args:
  id: Text
  label: Text
  emptyMessage: Option<Text>
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-rows" label={label} emptyMessage={emptyMessage}>{children}</Column>
