---
summary: A map of distinct keys to values the person adds and removes, empty at first; each entry is the controls in the body, named key and value, and the draft holds the list of the entries, each its key and value, in their order under the form key. Put the controls of one entry in the body; addLabel and removeLabel are the texts of the buttons that add an entry and remove one, keyMessage and valueMessage name an entry's key and value in a message by the map's label and the entry's position, missingMessage an entry without one, and duplicateMessage a key two entries hold.
args:
  id: Text
  name: Text
  label: Text
  addLabel: Text = "Add"
  removeLabel: Text = "Remove"
  keyMessage: Text = "{label} key {position}"
  valueMessage: Text = "{label} value {position}"
  missingMessage: Text = "{label}: no value given"
  duplicateMessage: Text = "{label}: the key {key} is given twice, in entries {earlier} and {later}; a map's keys are distinct"
  children: html
---
<Column id={id} role="group" control="MapField" variant="kit-map" label={label} addLabel={addLabel} removeLabel={removeLabel} keyMessage={keyMessage} valueMessage={valueMessage} missingMessage={missingMessage} duplicateMessage={duplicateMessage} name={name}>{children}</Column>
