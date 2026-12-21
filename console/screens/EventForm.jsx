---
summary: The form of one event of one instance in a disclosure that its name opens, named for a screen reader by the message disclosureName with the event's and the instance's names, whether the instance's state has a transition on the event, while an event of a type without a machine is available with no note, the refusals the event may answer, every input as a typed control, then the answer, in the kit's Form, whose messages of a failed submission name its status, code, reason or detail.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
  event: ui::ServiceEvent
  disclosureName: Text = "{event} {instance}"
---
<Disclosure id="event" label={event.name} accessibleName={disclosureName(event: event.name, instance: instance.name)} available={count(type.states) == 0}>
  <Form id="form" label={event.name} as="form" onSubmit={fireEvent(path: event.firePath, id: instance.name, event: event.name, args: form.draft)}>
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
  </Form>
</Disclosure>
