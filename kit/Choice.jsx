---
summary: One required member of a closed set, none selected at first; the draft holds the value of the selected option under its form key, with the name of its closed set when closedSet names one, as a member of spec-model/2 needs; for spec-model/1 leave closedSet out.
args:
  id: Text
  name: Text
  label: Text
  closedSet: Option<Text>
  children: html
---
<Column id={id} role="choice" control="Choice" variant="kit-choice" label={label} name={name} closedSet={closedSet}>{children}</Column>
