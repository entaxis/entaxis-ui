---
summary: One instance on spec-service/4, its lifecycle state, its params, state fields and lets by name (a let nobody knows shown as unknown), the run error of each let that stopped, and the form of each operation it admits now, with the note unknownNote when whether the operation moves depends on what the form gives.
args:
  type: ui::ServiceType
  instance: ui::ServiceInstance4
  unknownNote: Text = "depends on your inputs"
---
<Card id="instance">
  <Inline id="head">
    <Subheading id="id">{instance.name}</Subheading>
    <If test={instance.lifecycle != ""}>
      <Badge id="state">{instance.lifecycle}</Badge>
    </If>
  </Inline>
  <Collection id="values" label="Values">
    <Each of={instance.params} as="param">
      <Paragraph id="param" key={param.field}>{param.field} = {param.value}</Paragraph>
    </Each>
    <Each of={instance.state} as="entry">
      <Paragraph id="value" key={entry.field}>{entry.field} = {entry.value}</Paragraph>
    </Each>
    <Each of={instance.lets} as="computed">
      <Paragraph id="let" key={computed.field}>{computed.field} = {computed.value}</Paragraph>
    </Each>
    <Each of={instance.fields} as="recordField">
      <Paragraph id="field" key={recordField.field}>{recordField.field} = {recordField.value}</Paragraph>
    </Each>
    <Each of={instance.runErrors} as="failure">
      <Paragraph id="run-error" key={failure.field}>{failure.field}: run error {failure.runError.code}: {failure.runError.message}</Paragraph>
    </Each>
  </Collection>
  <Stack id="commands">
    <Each of={instance.commands} as="command">
      <Stack id="command" key={command.name}>
        <If test={command.unknown}>
          <Paragraph id="unknown">{unknownNote}</Paragraph>
        </If>
        <Each of={type.events} as="event">
          <Stack id="operation" key={event.name}>
            <If test={event.name == command.name}>
              <EventForm4 type={type} instance={instance} event={event} />
            </If>
          </Stack>
        </Each>
      </Stack>
    </Each>
  </Stack>
  <Stack id="queries">
    <Each of={instance.queries} as="query">
      <Stack id="query" key={query.name}>
        <If test={query.unknown}>
          <Paragraph id="unknown">{unknownNote}</Paragraph>
        </If>
        <Each of={type.events} as="event">
          <Stack id="operation" key={event.name}>
            <If test={event.name == query.name}>
              <EventForm4 type={type} instance={instance} event={event} />
            </If>
          </Stack>
        </Each>
      </Stack>
    </Each>
  </Stack>
</Card>
