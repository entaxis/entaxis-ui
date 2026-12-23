---
summary: One step of a StepTrack, its name above the word of its state. Each tone has a mark of its own shape before the word, so a state shows without its color; tones maps the words of the page to their tones by their text, as it does for a Badge.
args:
  id: Text
  name: Value
  state: Value
  tones: Text = "Open=neutral, Running=info, Done=ok, Failed=error, Stopped=warn, *=neutral"
---
<ListItem id={id} variant="kit-step">
  <Label id="name">{name}</Label>
  <Badge id="state" tone={state} tones={tones}>{state}</Badge>
</ListItem>
