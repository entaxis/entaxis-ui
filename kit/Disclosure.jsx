---
summary: A section closed at first, or open with opened true, which the person opens and closes by its label; its children show while it is open. accessibleName, when given, names it apart from the label it shows, beginning with that label, such as a message of the row that tells the disclosures of a list apart. available, when true, says its action is available, as an Available note it holds does; in an ActionRow a closed Disclosure that is available by neither is hidden, and the first available one is the row's primary action. Left out or false, available leaves it to the notes.
args:
  id: Text
  label: Text
  accessibleName: Option<Text>
  available: Option<Bool>
  opened: Option<Bool>
  children: html
---
<Column id={id} role="group" control="Disclosure" variant="kit-disclosure" label={label} accessibleName={accessibleName} available={available} opened={opened}>{children}</Column>
