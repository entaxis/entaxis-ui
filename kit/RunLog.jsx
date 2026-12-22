---
summary: The lines a run in the page wrote, oldest first, each toned by its stream, in a scrolling log that keeps its end in view and announces new lines; above them, the count of the lines dropped past the run's keep, named by droppedLabel.
args:
  id: Text
  label: Text
  lines: List<ui::OutputLine>
  dropped: Natural
  droppedLabel: Text = "earlier lines dropped"
---
<Column id={id} role="group" variant="kit-run">
  <If test={dropped > 0}>
    <Label id="dropped">{dropped} {droppedLabel}</Label>
  </If>
  <Column id="log" role="log" label={label} variant="kit-run-log">
    <Column id="lines" role="group" variant="kit-run-lines">
      <Each of={lines} as="line">
        <RunLine id="line" key={line.seq} stream={line.stream}>{line.text}</RunLine>
      </Each>
    </Column>
  </Column>
</Column>
