---
summary: The levels of a kettle as its model declares them - a list of the levels, for each its values with their sources, what it rolls up, what it derives again, the scenarios it keeps and the way down to it; and the small kettle, a variant of the top, whose changed values cite another source.
args:
  levels: List<ui::Level>
  travel: ui::System
---
<Stack id="levels">
  <Heading id="title">The levels of a kettle</Heading>
  <LevelList id="list" levels={levels}/>
  <Each of={levels} as="l">
    <Panel id="panel" key={l.key}>
      <PanelHeader id="head"><Subheading id="name">{l.system.name}</Subheading></PanelHeader>
      <Paragraph id="summary">{l.system.summary}</Paragraph>
      <Paragraph id="cited">{l.fidelity.cited} of {l.fidelity.params} numbers name a source, {l.fidelity.citedShare.text}</Paragraph>
      <DeclaredTable id="values" label="Values" parameters={l.system.parameters}/>
      <RollUpTable id="rollUp" label="Rolled up" quantities={l.rollUp}/>
      <DerivedTable id="derived" label="Derived again" quantities={l.abstracts}/>
      <BulletList id="kept">
        <Each of={l.kept} as="k" keyBy="index">
          <Item id="scenario">{k}</Item>
        </Each>
      </BulletList>
      <NumberedList id="chain">
        <Each of={l.chain} as="s">
          <Item id="step" key={s.name}>{s.name}: {s.detail}</Item>
        </Each>
      </NumberedList>
    </Panel>
  </Each>
  <Subheading id="variant">{travel.name}, {travel.variant}</Subheading>
  <Paragraph id="difference">{travel.summary}</Paragraph>
  <DeclaredTable id="small" label="The small kettle" parameters={travel.parameters}/>
</Stack>
