---
summary: The console of a service model in an application frame, its banner with its brand and a note, then its main content, one segment per service type.
args:
  service: ui::Service
---
<AppShell id="console">
  <PageHeader id="header">
    <Brand id="title">Service console</Brand>
    <Label id="source">Generated from the service model</Label>
  </PageHeader>
  <PageMain id="main">
    <SegmentedTabs id="types" label="Service types">
      <Each of={service.types} as="type">
        <Tab id="type" key={type.name} label={type.name}>
          <TypeScreen type={type} />
        </Tab>
      </Each>
    </SegmentedTabs>
  </PageMain>
</AppShell>
