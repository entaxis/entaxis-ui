---
summary: One required member of a closed set, none selected at first, or with initial the option of that value, which the choice follows in the data until the person chooses; then a poll never changes it, and changedMessage notes that the data changed under it. The draft holds the value of the selected option under its form key, with the name of its closed set when closedSet names one, as a member of spec-model/2 needs; for spec-model/1 leave closedSet out.
args:
  id: Text
  name: Text
  label: Text
  closedSet: Option<Text>
  initial: Option<Text>
  changedMessage: Text = "{label}: the answer changed on the server since you chose; your choice is kept"
  children: html
---
<Column id={id} role="choice" control="Choice" variant="kit-choice" label={label} name={name} closedSet={closedSet} initial={initial} changedMessage={changedMessage}>{children}</Column>
