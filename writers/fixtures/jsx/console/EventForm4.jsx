---
summary: The form of one operation of one instance on spec-service/4, every input as a typed control sent as a value of spec-model/2, then the answer, a trace line of spec-model/2; the messages of a failed submission name its status, code, reason or detail.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance4
  event: ui::ServiceEvent
---
<Column id="event" role="group" control="Form" variant="kit-form" label={event.name} as="form" onSubmit={fireEvent4(path: event.firePath, id: instance.name, event: event.name, args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown" unknownMessage="It is not known whether the request took effect; check the state before you send it again" repeatedMessage="The request from before was answered">
  <Collection id="refusals" label="Refusals">
    <Each of={event.refusals} as="refusal">
      <Badge id="refusal" key={refusal}>{refusal}</Badge>
    </Each>
  </Collection>
  <Each of={event.inputs} as="input">
    <InputControl key={input.name} input={input} label={input.label} />
  </Each>
  <SubmitButton id="fire">{event.name}</SubmitButton>
  <TraceLine4 form={form} />
</Column>
