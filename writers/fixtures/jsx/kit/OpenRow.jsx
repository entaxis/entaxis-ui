---
summary: A row a person opens; its first part is the RowHead, which always shows, and the rest shows while the row is open. With opened true it is open at first.
args:
  id: Text
  opened: Option<Bool>
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-open-row" opened={opened}>{children}</Column>
