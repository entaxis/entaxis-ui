---
summary: A heading of the given level, 1 to 6; a document's title is 1, a section one deeper than the section that holds it.
args:
  id: Text
  level: Natural
  children: html
---
<Text id={id} role="heading" level={level}>{children}</Text>
