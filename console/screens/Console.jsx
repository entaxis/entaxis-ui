---
summary: The console of a service model in an application frame, its header, then one segment per service type.
args:
  service: ui::Service
---
<AppShell id="console">
  <Header id="header">
    <Brand id="title">Service console</Brand>
    <Label id="source">Generated from the service model</Label>
  </Header>
  <SegmentedTabs id="types" label="Service types">
    <Each of={service.types} as="type">
      <Tab id="type" key={type.name} label={type.name}>
        <TypeScreen type={type} />
      </Tab>
    </Each>
  </SegmentedTabs>
</AppShell>
