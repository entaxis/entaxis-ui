---
summary: Request submission of the containing form; its variant sets its emphasis, primary on the accent, secondary on the control color as any other button, or quiet without a ground.
args:
  id: Text
  variant: Text = "primary"
  children: html
---
<Text id={id} role="button" control="SubmitButton" variant="kit-submit" emphasis={variant}>{children}</Text>
