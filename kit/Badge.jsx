---
summary: A short, visible label in small capitals; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value that tones maps to its tone, the entry * giving the tone of any other value.
args:
  id: Text
  tone: Text = "neutral"
  tones: Text = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
  children: html
---
<Text id={id} role="paragraph" variant="kit-badge" tone={tone} tones={tones}>{children}</Text>
