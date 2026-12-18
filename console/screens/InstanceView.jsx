---
summary: One instance as a compact card, its name and its state, toned by its name, in its head, every field value or the run error of a field in error by its name, a list as one chip per item, a flag as a chip and an empty text as a muted note, and one disclosure per event that opens its form.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
---
<Card id="instance">
  <PanelHeader id="head">
    <SectionHeading id="id" level={3}>{instance.name}</SectionHeading>
    <If test={instance.state != ""}>
      <Badge id="state" tone={instance.state} tones="Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral">{instance.state}</Badge>
    </If>
  </PanelHeader>
  <Properties id="values">
    <Each of={instance.values} as="entry">
      <Property id="value" key={entry.field}>
        <PropertyName id="field">{entry.field}</PropertyName>
        <If test={entry.value.kind == "list"}>
          <Each of={entry.value.items} as="item" keyBy="index">
            <PropertyChip id="item">{item}</PropertyChip>
          </Each>
          <Else>
            <If test={entry.value == ""}>
              <PropertyNote id="empty">empty</PropertyNote>
              <Else>
                <If test={entry.value.kind == "bool"}>
                  <PropertyChip id="flag">{entry.value}</PropertyChip>
                  <Else>
                    <PropertyValue id="shown">{entry.value}</PropertyValue>
                  </Else>
                </If>
              </Else>
            </If>
          </Else>
        </If>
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
