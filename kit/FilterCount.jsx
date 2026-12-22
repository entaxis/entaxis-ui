---
summary: How many of the rows of a Filtered show, by shownMessage, which names both numbers; its text is what the page says while no script runs, when every row shows.
args:
  id: Text
  shownMessage: Text = "{shown} of {total}"
  children: html
---
<Text id={id} role="status" control="FilterCount" variant="kit-filter-count" shownMessage={shownMessage}>{children}</Text>
