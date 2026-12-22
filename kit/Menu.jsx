---
summary: A button that opens a list of links over what stands below it; its children are TextLink components, and a link chosen closes it.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-menu" label={label}>{children}</Column>
