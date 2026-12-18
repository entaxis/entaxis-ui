---
summary: One service type, its declaration from the model and its instances from the service; the messages of a failed read name its status, code, reason or detail.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Subheading id="name">{type.name}</Subheading>
  <TypeView type={type} />
  <Query source="instances" path={type.listPath} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="live">
      <If test={list.phase == Failed}>
        <AccessNotice id="read-error">Could not read {type.listPath}: {list.error}</AccessNotice>
      </If>
      <Collection id="instances" label={type.listPath}>
        <Each of={list.data} as="instance">
          <InstanceView key={instance.name} type={type} instance={instance} />
        </Each>
      </Collection>
    </Stack>
  </Query>
</Stack>
