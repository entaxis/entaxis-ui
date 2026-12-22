---
summary: A button that requests its action when pressed, such as the start or the stop of a run in the page; its variant sets its emphasis as a SubmitButton's does, primary on the accent, secondary on the control color or quiet without a ground. label, when given, is its accessible name in place of its text; it may be left out.
args:
  id: Text
  variant: Text = "primary"
  label: Option<Text>
  children: html
---
<Text id={id} role="button" control="ActionButton" variant="kit-action" emphasis={variant} label={label}>{children}</Text>
