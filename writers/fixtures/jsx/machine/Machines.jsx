---
summary: The machine of each type a service serves, drawn when the page is built from the service's model, its state, enabled transitions, last step and the transitions whose guard is undecided or failed marked from a simulation the page reads from its route _/machine/{type}. A type without a machine has no state field and shows nothing.
args:
  title: Text
  service: ui::Service
---
<Stack id="machines">
  <Heading id="title">{title}</Heading>
  <Each of={service.types} as="t">
    <Stack key={t.name} id="type">
      <If test={t.stateField != ""}>
        <Stack id="machine">
          <Subheading id="name">{t.name}</Subheading>
          <Query source="machineSim" type={t.name} as="sim" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
            <Stack id="sim">
              <If test={sim.phase == Failed}>
                <AccessNotice id="sim-error">Could not simulate {t.name}: {sim.error}</AccessNotice>
              </If>
              <MachineGraph id="graph" label={t.name} graph={t.graph} current={sim.data.state} enabled={sim.data.enabled} taken={sim.data.taken} maybe={sim.data.maybe} failing={sim.data.failing} />
            </Stack>
          </Query>
        </Stack>
      </If>
    </Stack>
  </Each>
</Stack>
