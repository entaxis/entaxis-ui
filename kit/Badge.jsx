---
summary: A short, visible label in small capitals; its tone, neutral, ok, warn or error, colors it.
args:
  id: Text
  tone: Text = "neutral"
  children: html
---
<Text id={id} role="paragraph" variant="kit-badge" tone={tone}>{children}</Text>
