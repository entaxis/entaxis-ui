---
summary: A list of values the person adds and removes, empty at first; each item is the control in the body, named item, and the draft holds the list of their values in their order under the form key. Put the control of one item in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="ListField" variant="kit-list" label={label} name={name}>{children}</Column>
