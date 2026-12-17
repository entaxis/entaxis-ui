---
summary: An optional value, absent until the person gives it; then the control in the body, named value, holds it, and the draft holds that value under the form key, or nothing while it is absent. Put the control of the value in the body.
args:
  id: Text
  name: Text
  label: Text
  children: html
---
<Column id={id} role="group" control="OptionalField" variant="kit-optional" label={label} name={name}>{children}</Column>
