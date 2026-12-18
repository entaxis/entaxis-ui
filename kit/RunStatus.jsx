---
summary: The phase of a run in the page as a badge, toned by the phase, running as ok and failed as an error, and its exit status once it has ended, after exitLabel.
args:
  id: Text
  run: ui::RunState
  exitLabel: Text = "exit"
---
<Row id={id} role="group" variant="kit-inline">
  <Badge id="phase" tone={run.phase} tones="Running=ok, Failed=error, *=neutral">{run.phase}</Badge>
  <If test={run.phase == Ended}>
    <Label id="exit">{exitLabel} {run.status}</Label>
  </If>
</Row>
