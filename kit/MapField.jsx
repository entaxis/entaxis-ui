---
summary: A map of distinct keys to values the person adds and removes, empty at first; each entry is the controls in the body, named key and value, and the draft holds the list of the entries, each its key and value, in their order under the form key. Put the controls of one entry in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="MapField" variant="kit-map" label={label} name={name}>{children}</Column>
