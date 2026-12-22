---
summary: The answer to the last submission of an event form, a refusal by name, or the failure, with a run error by name.
args:
  form: ui::FormScope<ui::TraceLine>
---
<Stack id="answer">
  <If test={form.phase == Pending}>
    <AccessNotice id="pending">Sending</AccessNotice>
  </If>
  <If test={form.phase == Failed}>
    <If test={form.note != ""}>
      <AccessNotice id="unknown">{form.note} ({form.error})</AccessNotice>
      <Else>
        <If test={form.runError != ""}>
          <AccessNotice id="run-error">Run error {form.runError}: {form.error}</AccessNotice>
          <Else>
            <AccessNotice id="failed">Request failed: {form.error}</AccessNotice>
          </Else>
        </If>
      </Else>
    </If>
  </If>
  <If test={form.phase == Answered}>
    <Stack id="line">
      <If test={form.note != ""}>
        <AccessNotice id="repeated">{form.note}</AccessNotice>
      </If>
      <If test={form.answer.refusal != ""}>
        <AccessNotice id="refusal">Step {form.answer.step}: refusal {form.answer.refusal}</AccessNotice>
        <Else>
          <If test={form.answer.outcome == Moved}>
            <AccessNotice id="moved">Step {form.answer.step}: {form.answer.from} to {form.answer.to}</AccessNotice>
            <Else>
              <AccessNotice id="outcome">Step {form.answer.step}: {form.answer.outcome} in state {form.answer.from}</AccessNotice>
            </Else>
          </If>
        </Else>
      </If>
      <Each of={form.answer.violations} as="violation">
        <Paragraph id="violation" key={violation}>Violates {violation}</Paragraph>
      </Each>
    </Stack>
  </If>
</Stack>
