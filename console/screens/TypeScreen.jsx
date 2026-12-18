---
summary: One service type, a toolbar of its facts, its declaration from the model in panels and its instances from the service as a grid of cards under the status of their read; the messages of a failed read name its status, code, reason or detail, or the method and path its recorded answers do not answer.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Toolbar id="toolbar">
    <Subheading id="name">{type.name}</Subheading>
    <StatTile id="path">
      <Label id="label">Path</Label>
      <Paragraph id="value">{type.listPath}</Paragraph>
    </StatTile>
    <If test={type.stateField != ""}>
      <StatTile id="state-field">
        <Label id="label">State field</Label>
        <Paragraph id="value">{type.stateField}</Paragraph>
      </StatTile>
    </If>
  </Toolbar>
  <TypeView type={type} />
  <Query source="instances" path={type.listPath} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}" unrecordedMessage="not recorded: {method} {path}">
    <Stack id="live">
      <PanelHeader id="instances-head">
        <SectionHeading id="instances-title" level={3}>Instances</SectionHeading>
        <Status id="read">{list.phase}</Status>
      </PanelHeader>
      <If test={list.phase == Failed}>
        <AccessNotice id="read-error">Could not read {type.listPath}: {list.error}</AccessNotice>
      </If>
      <CardGrid id="instances" label={type.listPath}>
        <Each of={list.data} as="instance">
          <InstanceView key={instance.name} type={type} instance={instance} />
        </Each>
      </CardGrid>
    </Stack>
  </Query>
</Stack>
