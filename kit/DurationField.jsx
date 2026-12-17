---
summary: A single-line field for a duration, which always needs one, written as a natural number and its unit ms, s, m or h; the draft holds it in milliseconds under its form key. Put the instructions in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Text id={id} role="field" control="DurationField" variant="kit-field" label={label} name={name}>{children}</Text>
