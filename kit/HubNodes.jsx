---
summary: The labelled collection of one side of a Hub; its children are HubNode components, each joined to the center by a line.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="collection" control="Collection" variant="kit-hub-nodes" label={label}>{children}</Column>
