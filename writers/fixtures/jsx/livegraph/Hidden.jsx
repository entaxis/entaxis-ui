---
summary: The machine of one type drawn from the graph its simulation answers at run time, from the route _/machine/{type}/live, once in the second panel of segmented tabs and once in a closed disclosure, both hidden when the answer arrives, as entaxis-studio opens on its first tab; the runtime places each graph when it is rendered.
args:
  title: Text
---
<Stack id="hidden">
  <Heading id="title">{title}</Heading>
  <Query source="liveSim" type="Article" as="sim" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="sim">
      <If test={sim.phase == Failed}>
        <AccessNotice id="sim-error">Could not simulate the article: {sim.error}</AccessNotice>
      </If>
      <SegmentedTabs id="views" label="Views">
        <Tab id="state" label="State">
          <Stack id="state-detail">
            <Paragraph id="current">The article is in {sim.data.state}.</Paragraph>
            <DataTable id="history">
              <TableCaption id="label">Review history</TableCaption>
              <TableRow id="head">
                <TableHeader id="revision">Revision</TableHeader>
                <TableHeader id="review">Review</TableHeader>
                <TableHeader id="state">State</TableHeader>
              </TableRow>
              <TableRow id="first">
                <TableCell id="revision">article-revision-de9e77097c14da5690dd2a97e8fa</TableCell>
                <TableCell id="review">First reading</TableCell>
                <TableCell id="state">{sim.data.state}</TableCell>
              </TableRow>
            </DataTable>
          </Stack>
        </Tab>
        <Tab id="machine" label="Machine">
          <MachineGraph id="tab-graph" label="Article in a tab" graph={sim.data.graph} current={sim.data.state} />
        </Tab>
      </SegmentedTabs>
      <Disclosure id="more" label="Machine">
        <MachineGraph id="disclosure-graph" label="Article in a disclosure" graph={sim.data.graph} current={sim.data.state} />
      </Disclosure>
    </Stack>
  </Query>
</Stack>
