---
summary: An optional value, absent until the person gives it; then the control in the body, named value, holds it, and the draft holds that value under the form key, or nothing while it is absent. Put the control of the value in the body; valueMessage names the value in a message by the field's label, and missingMessage a value the control does not hold.
args:
  id: Text
  name: Text
  label: Text
  valueMessage: Text = "{label} value"
  missingMessage: Text = "{label}: no value given"
  children: html
---
<Column id={id} role="group" control="OptionalField" variant="kit-optional" label={label} valueMessage={valueMessage} missingMessage={missingMessage} name={name}>{children}</Column>
