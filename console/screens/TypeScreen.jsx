---
summary: One service type, its declaration from the model and its instances from the service as a grid of cards; the messages of a failed read name its status, code, reason or detail.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Subheading id="name">{type.name}</Subheading>
  <TypeView type={type} />
  <Query source="instances" collection={type.collection} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Stack id="live">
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
