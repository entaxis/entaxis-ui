---
summary: Label and value pairs as horizontal bars in the order given, each with its value shown, named by its label; a bar is as long as its value's share of the largest value. Its children are RankedBar components.
args:
  id: Text
  label: Text
  children: html
---
<BarList id={id} label={label} variant="kit-bars">{children}</BarList>
