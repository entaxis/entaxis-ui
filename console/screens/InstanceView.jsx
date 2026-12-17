---
summary: One instance, its state, every field value and one form per event.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance
---
<Card id="instance">
  <Inline id="head">
    <Subheading id="id">{instance.name}</Subheading>
    <Badge id="state">{instance.state}</Badge>
  </Inline>
  <Collection id="values" label="Values">
    <Each of={instance.values} as="entry">
      <Paragraph id="value" key={entry.field}>{entry.field} = {entry.value}</Paragraph>
    </Each>
  </Collection>
  <Stack id="events">
    <Each of={type.events} as="event">
      <EventForm key={event.name} type={type} instance={instance} event={event} />
    </Each>
  </Stack>
</Card>
