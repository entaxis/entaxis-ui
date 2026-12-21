---
summary: One service type, a toolbar of its facts, its declaration from the model in panels and its instances from the service as a grid of cards under the status of their read, read from spec-service/4 when the service is built from spec-model/2; the messages of a failed read name its status, code, reason or detail.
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
  <If test={type.model == SpecModel2}>
    <Query source="instances4" path={type.listPath} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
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
            <InstanceView4 key={instance.name} type={type} instance={instance} />
          </Each>
        </CardGrid>
      </Stack>
    </Query>
    <Else>
      <Query source="instances" path={type.listPath} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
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
    </Else>
  </If>
</Stack>
