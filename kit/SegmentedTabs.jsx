---
summary: One labelled choice of panels shown as a segmented control; its direct children are Tab components.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="Tabs" variant="kit-segmented" label={label}>{children}</Column>
