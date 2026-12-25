---
summary: A kettle and its variants beside each other, each with the values its model declares, what a value is called, and the source it cites.
args:
  kettles: List<ui::System>
---
<Stack id="kettles">
  <Heading id="title">Three kettles</Heading>
  <Each of={kettles} as="k">
    <Panel id="panel" key={k.key}>
      <PanelHeader id="head">
        <Subheading id="name">{k.name}</Subheading>
        <If test={present(k.variant)}>
          <Badge id="variant">{k.variant}</Badge>
        </If>
      </PanelHeader>
      <Paragraph id="summary">{k.summary}</Paragraph>
      <DeclaredTable id="values" label="Values" parameters={k.parameters}/>
    </Panel>
  </Each>
</Stack>
