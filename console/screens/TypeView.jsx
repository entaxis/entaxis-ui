---
summary: The declaration of a service type, read from the model at build time, its fields and states in labelled rows and its transitions in a table in a section closed at first.
args:
  type: ui::ServiceType
---
<Stack id="declaration">
  <Inline id="fields-row">
    <Label id="fields-label">Fields</Label>
    <TagList id="fields" label="Fields">
      <Each of={type.fields} as="field">
        <Inline id="field" key={field.name}>
          <Paragraph id="field-type">{field.name}: {field.typeText}</Paragraph>
          <If test={field.scope}>
            <Badge id="scope">scope</Badge>
          </If>
          <If test={field.derived}>
            <Badge id="derived">derived</Badge>
          </If>
        </Inline>
      </Each>
    </TagList>
  </Inline>
  <If test={type.stateField != ""}>
    <Stack id="machine">
      <Inline id="states-row">
        <Label id="states-label">States</Label>
        <TagList id="states" label="States">
          <Each of={type.states} as="state">
            <Badge id="state" key={state}>{state}</Badge>
          </Each>
        </TagList>
      </Inline>
      <Disclosure id="transitions-section" label="Transitions">
        <DataTable id="transitions">
          <TableRow id="head">
            <TableHeader id="from">From</TableHeader>
            <TableHeader id="to">To</TableHeader>
            <TableHeader id="event">Event</TableHeader>
            <TableHeader id="refusal">Refused</TableHeader>
          </TableRow>
          <Each of={type.transitions} as="move">
            <TableRow id="transition" key={move.index}>
              <TableCell id="from">{move.from}</TableCell>
              <TableCell id="to">{move.to}</TableCell>
              <TableCell id="event">{move.event}</TableCell>
              <TableCell id="refusal">{move.refusal}</TableCell>
            </TableRow>
          </Each>
        </DataTable>
      </Disclosure>
    </Stack>
  </If>
</Stack>
