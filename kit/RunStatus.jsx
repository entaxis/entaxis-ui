---
summary: The phase of a run in the page as a badge, toned by the phase, running as ok and failed as an error; its exit status once it has ended, after exitLabel; and the requirement keys its host admitted open, after openLabel, when there are any.
args:
  id: Text
  run: ui::RunState
  exitLabel: Text = "exit"
  openLabel: Text = "admitted open:"
---
<Row id={id} role="group" variant="kit-inline">
  <Badge id="phase" tone={run.phase} tones="Running=ok, Failed=error, *=neutral">{run.phase}</Badge>
  <If test={run.phase == Ended}>
    <Label id="exit">{exitLabel} {run.status}</Label>
  </If>
  <If test={count(run.open) > 0}>
    <Label id="open">{openLabel} {run.open}</Label>
  </If>
</Row>
