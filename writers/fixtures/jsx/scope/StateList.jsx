---
summary: The states of a machine, the initial one marked.
args:
  machine: Machine
---
<Collection id="states" label="States">
  <Each of={machine.states} as="state">
    <Inline id="state" key={state}>
      <Badge id="name">{state}</Badge>
      <If test={state == machine.initial}>
        <Badge id="initial">initial</Badge>
      </If>
    </Inline>
  </Each>
</Collection>
