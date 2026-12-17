---
summary: The console of a service model, one tab per service type.
args:
  service: ui::Service
---
<Stack id="console">
  <Heading id="title">Service console</Heading>
  <Tabs id="types" label="Service types">
    <Each of={service.types} as="type">
      <Tab id="type" key={type.name} label={type.name}>
        <TypeScreen type={type} />
      </Tab>
    </Each>
  </Tabs>
</Stack>
