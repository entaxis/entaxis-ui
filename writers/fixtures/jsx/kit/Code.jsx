---
summary: A block of code in its language, its text kept as written; the language names it for a reader or a highlighter. A line wider than the block scrolls in it, by the arrow keys too; label, which may be left out, is its accessible name.
args:
  id: Text
  label: Option<Text>
  language: Text
  children: html
---
<Text id={id} role="code" label={label} language={language}>{children}</Text>
