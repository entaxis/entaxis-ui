---
summary: A labelled collection of rows ruled apart from one another, such as OpenRow components. While it has none it shows emptyMessage in their place.
args:
  id: Text
  label: Text
  emptyMessage: Text = "No entries"
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-row-list" label={label} emptyMessage={emptyMessage}>{children}</Column>
