---
summary: One value of a Filter, chosen by its text; its value is the text of the rows' badges it chooses, and one without a value chooses every row.
args:
  id: Text
  value: Option<Text>
  children: html
---
<Text id={id} role="option" control="Option" value={value}>{children}</Text>
