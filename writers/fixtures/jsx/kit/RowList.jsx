---
summary: A labelled collection of rows ruled apart from one another, such as OpenRow components.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-row-list" label={label}>{children}</Column>
