---
summary: One service type, its declaration from the model and its instances from the service, read from spec-service/4 when the service is built from spec-model/2; the messages of a failed read name its status, code, reason or detail.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Subheading id="name">{type.name}</Subheading>
  <TypeView type={type} />
  <If test={type.model == SpecModel2}>
    <Query source="instances4" collection={type.collection} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
      <Stack id="live">
        <If test={list.phase == Failed}>
          <AccessNotice id="read-error">Could not read {type.collection}: {list.error}</AccessNotice>
        </If>
        <Collection id="instances" label={type.collection}>
          <Each of={list.data} as="instance">
            <InstanceView4 key={instance.name} type={type} instance={instance} />
          </Each>
        </Collection>
      </Stack>
    </Query>
    <Else>
      <Query source="instances" collection={type.collection} as="list" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
        <Stack id="live">
          <If test={list.phase == Failed}>
            <AccessNotice id="read-error">Could not read {type.collection}: {list.error}</AccessNotice>
          </If>
          <Collection id="instances" label={type.collection}>
            <Each of={list.data} as="instance">
              <InstanceView key={instance.name} type={type} instance={instance} />
            </Each>
          </Collection>
        </Stack>
      </Query>
    </Else>
  </If>
</Stack>
