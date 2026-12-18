---
summary: The machine of one type drawn from the graph its simulation answers at run time, from the route _/machine/{type}/live, with its state, enabled transitions, last step and the transitions whose guard is undecided or failed marked; the runtime places the graph with the layout library's wasm module whenever the graph changes.
args:
  title: Text
---
<Stack id="live">
  <Heading id="title">{title}</Heading>
  <Query source="liveSim" type="Article" as="sim" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="sim">
      <If test={sim.phase == Failed}>
        <AccessNotice id="sim-error">Could not simulate the article: {sim.error}</AccessNotice>
      </If>
      <MachineGraph id="graph" label="Article" graph={sim.data.graph} current={sim.data.state} enabled={sim.data.enabled} taken={sim.data.taken} maybe={sim.data.maybe} failing={sim.data.failing} />
    </Stack>
  </Query>
</Stack>
