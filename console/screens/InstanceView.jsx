---
summary: One instance as a compact card, its name and state in its head, every field value or the run error of a field in error by its name, and one disclosure per event that opens its form.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
---
<Card id="instance">
  <PanelHeader id="head">
    <SectionHeading id="id" level={3}>{instance.name}</SectionHeading>
    <If test={instance.state != ""}>
      <Badge id="state">{instance.state}</Badge>
    </If>
  </PanelHeader>
  <Properties id="values">
    <Each of={instance.values} as="entry">
      <Property id="value" key={entry.field}>
        <PropertyName id="field">{entry.field}</PropertyName>
        <PropertyValue id="shown">{entry.value}</PropertyValue>
      </Property>
    </Each>
    <Each of={instance.runErrors} as="failure">
      <Property id="run-error" key={failure.field}>
        <PropertyName id="field">{failure.field}</PropertyName>
        <PropertyValue id="error">run error {failure.runError}</PropertyValue>
      </Property>
    </Each>
  </Properties>
  <ActionRow id="events">
    <Each of={type.events} as="event">
      <EventForm key={event.name} type={type} instance={instance} event={event} />
    </Each>
  </ActionRow>
</Card>
