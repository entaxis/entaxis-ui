---
summary: Three kettles on a counter, drawn to scale by a script of the project, each with its declared values below the drawing.
args:
  kettles: List<ui::System>
---
<Stack id="counter">
  <Heading id="title">Three kettles on a counter</Heading>
  <Stage id="drawing" label="The kettles beside each other" about="The kettles stand beside each other, each as large as what it holds. Choose one in the drawing, or read their values below." script="counter::drawing" value={kettles} entries={kettles} within="counter.list" stop="Stop the drawing" />
  <Stack id="list">
    <Each of={kettles} as="k">
      <Panel id="panel" key={k.key}>
        <PanelHeader id="head">
          <Subheading id="name">{k.key}</Subheading>
        </PanelHeader>
        <DeclaredTable id="values" label="Values" parameters={k.parameters}/>
      </Panel>
    </Each>
  </Stack>
</Stack>
