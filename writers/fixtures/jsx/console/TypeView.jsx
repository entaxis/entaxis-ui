---
summary: The declaration of a service type, read from the model at build time, as a grid of panels of its fields as ruled rows of name and type and of its events with their inputs, then a panel of its states across the whole width, as chips toned by their names, its machine drawn as a graph of its states and moves without marks, and its transitions in a table closed at first.
args:
  type: ui::ServiceType
---
<Stack id="declaration">
  <PanelGrid id="panels">
    <Panel id="fields-panel">
      <PanelHeader id="head">
        <SectionHeading id="title" level={3}>Fields</SectionHeading>
      </PanelHeader>
      <FieldTable id="fields" label="Fields">
        <Each of={type.fields} as="field">
          <Inline id="field" key={field.name}>
            <Paragraph id="name">{field.name}</Paragraph>
            <Inline id="type">
              <Paragraph id="type-text">{field.typeText}</Paragraph>
              <If test={field.scope}>
                <Badge id="scope">scope</Badge>
              </If>
              <If test={field.derived}>
                <Badge id="derived">derived</Badge>
              </If>
            </Inline>
          </Inline>
        </Each>
      </FieldTable>
    </Panel>
    <Panel id="events-panel">
      <PanelHeader id="head">
        <SectionHeading id="title" level={3}>Events</SectionHeading>
      </PanelHeader>
      <FieldTable id="events" label="Events">
        <Each of={type.events} as="event">
          <Inline id="event" key={event.name}>
            <Paragraph id="name">{event.name}</Paragraph>
            <ChipRow id="inputs" label="Inputs">
              <Each of={event.inputs} as="input">
                <Paragraph id="input" key={input.name}>{input.name}: {input.typeText}</Paragraph>
              </Each>
            </ChipRow>
          </Inline>
        </Each>
      </FieldTable>
    </Panel>
  </PanelGrid>
  <If test={type.stateField != ""}>
    <Panel id="machine">
      <PanelHeader id="head">
        <SectionHeading id="title" level={3}>States</SectionHeading>
      </PanelHeader>
      <ChipRow id="states" label="States">
        <Each of={type.states} as="state">
          <Badge id="state" key={state} tone={state} tones="Open=ok, Active=ok, Done=info, Closed=info, Deleted=error, *=neutral">{state}</Badge>
        </Each>
      </ChipRow>
      <MachineGraph id="graph" label={type.name} graph={type.moves} />
      <Disclosure id="transitions-section" label="Transitions">
        <DataTable id="transitions">
          <TableRow id="head">
            <TableHeader id="from">From</TableHeader>
            <TableHeader id="event">Event</TableHeader>
            <TableHeader id="to">To</TableHeader>
            <TableHeader id="refusal">Refused</TableHeader>
          </TableRow>
          <Each of={type.transitions} as="move">
            <TableRow id="transition" key={move.index}>
              <TableCell id="from">{move.from}</TableCell>
              <TableCell id="event">{move.event}</TableCell>
              <TableCell id="to">{move.to}</TableCell>
              <TableCell id="refusal">{move.refusal}</TableCell>
            </TableRow>
          </Each>
        </DataTable>
      </Disclosure>
    </Panel>
  </If>
</Stack>
