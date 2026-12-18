---
summary: How a Kpi moved, small; its tone, neutral, ok, warn or error, colors it.
args:
  id: Text
  tone: Text = "neutral"
  children: html
---
<Text id={id} role="paragraph" variant="kit-kpi-trend" tone={tone}>{children}</Text>
