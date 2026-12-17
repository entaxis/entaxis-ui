---
summary: A list of values the person adds and removes, empty at first; each item is the control in the body, named item, and the draft holds the list of their values in their order under the form key. Put the control of one item in the body; addLabel and removeLabel are the texts of the buttons that add an item and remove one.
args:
  id: Text
  name: Text
  label: Text
  addLabel: Text = "Add"
  removeLabel: Text = "Remove"
  children: html
---
<Column id={id} role="group" control="ListField" variant="kit-list" label={label} addLabel={addLabel} removeLabel={removeLabel} name={name}>{children}</Column>
