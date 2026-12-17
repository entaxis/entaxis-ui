---
summary: One service type, its declaration from the model and its instances from the service.
args:
  type: ui::ServiceType
---
<Stack id="screen">
  <Subheading id="name">{type.name}</Subheading>
  <TypeView type={type} />
  <Query source="instances" collection={type.collection} as="list">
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
</Stack>
