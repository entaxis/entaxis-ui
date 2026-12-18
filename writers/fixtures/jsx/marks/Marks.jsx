---
summary: The machine of each type a service serves, drawn when the page is built from the service's model and marked with values the model gives then - for a state with transitions to itself, the state as current, the first transition as the step taken, its transitions to itself as guards that cannot be decided now and its transitions into Deleted as guards that stopped with an error - so a legend lists the marks in use. A type without a machine shows nothing.
args:
  title: Text
  service: ui::Service
---
<Stack id="marks">
  <Heading id="title">{title}</Heading>
  <Each of={service.types} as="t">
    <Stack key={t.name} id="type">
      <If test={t.stateField != ""}>
        <Each of={t.graph.edges} as="a" keyBy="index">
          <Stack id="loop">
            <If test={a.from == a.to}>
              <Each of={t.graph.edges} as="b" keyBy="index">
                <Stack id="gone">
                  <If test={b.from == a.from}>
                    <If test={b.to == "Deleted"}>
                      <MachineGraph id="graph" label={t.name} graph={t.graph} current={a.from} taken={0} maybe={a.transitions} failing={b.transitions} />
                    </If>
                  </If>
                </Stack>
              </Each>
            </If>
          </Stack>
        </Each>
      </If>
    </Stack>
  </Each>
</Stack>
