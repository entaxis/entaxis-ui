---
summary: A short, visible label in small capitals; its tone, neutral, ok, info, warn or error, colors it; with tones, tone is a value of any kind, such as the Boolean of a comparison, that tones maps to its tone by its text, the entry * giving the tone of any other value; with facet, its text is the value its row has for the Filter of that facet.
args:
  id: Text
  tone: Value = "neutral"
  tones: Text = "neutral=neutral, ok=ok, info=info, warn=warn, error=error, *=neutral"
  facet: Option<Text>
  children: html
---
<Text id={id} role="paragraph" variant="kit-badge" tone={tone} tones={tones} facet={facet}>{children}</Text>
