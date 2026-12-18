---
summary: A section closed at first, which the person opens and closes by its label; its children show while it is open. accessibleName, when given, names it apart from the label it shows, beginning with that label, such as a message of the row that tells the disclosures of a list apart.
args:
  id: Text
  label: Text
  accessibleName: Option<Text>
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-disclosure" label={label} accessibleName={accessibleName}>{children}</Column>
