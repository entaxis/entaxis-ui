---
summary: The form of one event of one instance in a disclosure that its name opens, whether the instance's state has a transition on the event, the refusals the event may answer, every input as a typed control, then the answer; the messages of a failed submission name its status, code, reason or detail.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
  event: ui::ServiceEvent
---
<Disclosure id="event" label={event.name}>
  <Column id="form" role="group" control="Form" variant="kit-form" label={event.name} as="form" onSubmit={fireEvent(collection: type.collection, id: instance.name, event: event.name, args: form.draft)} httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" timeoutMessage="no answer; the outcome is unknown">
    <If test={type.stateField != ""}>
      <Inline id="availability">
        <Each of={event.from} as="from">
          <Inline id="state" key={from}>
            <If test={from == instance.state}>
              <Available id="from">Available in {from}</Available>
            </If>
          </Inline>
        </Each>
        <Unavailable id="blocked">No transition on {event.name} from {instance.state}</Unavailable>
      </Inline>
      <Else>
        <Available id="always">Available in every state</Available>
      </Else>
    </If>
    <ChipRow id="refusals" label="Refusals">
      <Each of={event.refusals} as="refusal">
        <Badge id="refusal" key={refusal}>{refusal}</Badge>
      </Each>
    </ChipRow>
    <Each of={event.inputs} as="input">
      <InputControl key={input.name} input={input} label={input.label} />
    </Each>
    <SubmitButton id="fire">{event.name}</SubmitButton>
    <TraceLine form={form} />
  </Column>
</Disclosure>
