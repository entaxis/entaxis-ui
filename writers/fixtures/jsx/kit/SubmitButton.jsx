---
summary: Request submission of the containing form; its variant sets its emphasis, primary on the accent, secondary on the control color as any other button, or quiet without a ground. label, when given, is its accessible name in place of its text, which it begins with, such as the row of a table that the button acts on; it may be left out.
args:
  id: Text
  variant: Text = "primary"
  label: Option<Text>
  children: html
---
<Text id={id} role="button" control="SubmitButton" variant="kit-submit" emphasis={variant} label={label}>{children}</Text>
