---
summary: The form of one event of one instance, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
  event: ui::ServiceEvent
---
<Column id="event" role="group" control="Form" variant="kit-form" label={event.name} as="form" onSubmit={fireEvent(collection: type.collection, id: instance.name, event: event.name, args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown">
  <Collection id="refusals" label="Refusals">
    <Each of={event.refusals} as="refusal">
      <Badge id="refusal" key={refusal}>{refusal}</Badge>
    </Each>
  </Collection>
  <Each of={event.inputs} as="input">
    <InputControl key={input.name} input={input} label={input.label} />
  </Each>
  <SubmitButton id="fire">{event.name}</SubmitButton>
  <TraceLine form={form} />
</Column>
