---
summary: The types a studio serves and a simulation of each, read from the studio's own routes under _/studio, none of them under api/.
args:
  title: Text
---
<Stack id="studio">
  <Heading id="title">{title}</Heading>
  <Query source="studioTypes" as="types">
    <Stack id="live">
      <If test={types.phase == Failed}>
        <AccessNotice id="read-error">Could not read the types: {types.error}</AccessNotice>
      </If>
      <Collection id="types" label="Types">
        <Each of={types.data} as="t">
          <Stack key={t.name} id="type">
            <Paragraph id="name">{t.name}</Paragraph>
            <Query source="studioSim" type={t.name} as="sim">
              <Stack id="sim">
                <If test={sim.phase == Failed}>
                  <AccessNotice id="sim-error">Could not simulate {t.name}: {sim.error}</AccessNotice>
                </If>
                <If test={sim.phase == Ready}>
                  <Paragraph id="steps">{sim.data.steps} steps to {sim.data.state}</Paragraph>
                </If>
              </Stack>
            </Query>
          </Stack>
        </Each>
      </Collection>
    </Stack>
  </Query>
</Stack>
