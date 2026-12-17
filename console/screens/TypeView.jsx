---
summary: The declaration of a service type, read from the model at build time.
args:
  type: ui::ServiceType
---
<Stack id="declaration">
  <Collection id="fields" label="Fields">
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
  </Collection>
  <Collection id="states" label="States">
    <Each of={type.states} as="state">
      <Badge id="state" key={state}>{state}</Badge>
    </Each>
  </Collection>
  <Collection id="transitions" label="Transitions">
    <Each of={type.transitions} as="move">
      <Stack id="transition" key={move.index}>
        <If test={move.refusal != ""}>
          <Paragraph id="refused">{move.from} to {move.to} on {move.event}, refused {move.refusal}</Paragraph>
          <Else>
            <Paragraph id="move">{move.from} to {move.to} on {move.event}</Paragraph>
          </Else>
        </If>
      </Stack>
    </Each>
  </Collection>
</Stack>
