---
summary: One service type, a toolbar of its facts, its declaration from the model in panels and its instances from the service as a grid of cards under the status of their read; the messages of a failed read name its status, code, reason or detail.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Toolbar id="toolbar">
    <Subheading id="name">{type.name}</Subheading>
    <StatTile id="collection">
      <Label id="label">Collection</Label>
      <Paragraph id="value">{type.collection}</Paragraph>
    </StatTile>
    <If test={type.stateField != ""}>
      <StatTile id="state-field">
        <Label id="label">State field</Label>
        <Paragraph id="value">{type.stateField}</Paragraph>
      </StatTile>
    </If>
  </Toolbar>
  <TypeView type={type} />
  <Query source="instances" collection={type.collection} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="live">
      <PanelHeader id="instances-head">
        <SectionHeading id="instances-title" level={3}>Instances</SectionHeading>
        <Status id="read">{list.phase}</Status>
      </PanelHeader>
      <If test={list.phase == Failed}>
        <AccessNotice id="read-error">Could not read {type.collection}: {list.error}</AccessNotice>
      </If>
      <CardGrid id="instances" label={type.collection}>
        <Each of={list.data} as="instance">
          <InstanceView key={instance.name} type={type} instance={instance} />
        </Each>
      </CardGrid>
    </Stack>
  </Query>
</Stack>
