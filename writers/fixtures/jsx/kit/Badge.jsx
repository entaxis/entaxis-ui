---
summary: A short, visible label in small capitals; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value.
args:
  id: Text
  tone: Value = "neutral"
  tones: Text = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
  children: html
---
<Text id={id} role="paragraph" variant="kit-badge" tone={tone} tones={tones}>{children}</Text>
