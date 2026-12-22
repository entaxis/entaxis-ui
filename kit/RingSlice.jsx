---
summary: One part of a RingChart; the body is its label and value its value, shown at the end of its row; its tone, neutral, ok, info, warn or error, colors its arc and its dot; with tones, tone is a value of any kind that tones maps to its tone by its text, the entry * giving the tone of any other value.
args:
  id: Text
  value: Natural
  tone: Value = "neutral"
  tones: Text = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
  children: html
---
<RingPart id={id} value={value} tone={tone} tones={tones}>{children}</RingPart>
