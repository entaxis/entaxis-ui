---
summary: A section closed at first, which the person opens and closes by its label; its children show while it is open.
args:
  id: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-disclosure" label={label}>{children}</Column>
