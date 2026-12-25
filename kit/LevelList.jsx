---
summary: The levels of a model as a numbered list, one entry for each in the order the page names them - the level it gives itself, the name of its system, the system it refines and the part of it, and how much it holds, with what it adds to the level above.
args:
  id: Text
  levels: List<ui::Level>
  levelLabel: Text = "Level"
  refinesLabel: Text = "refines"
  partLabel: Text = "part"
  detailLabel: Text = "Detail:"
  addedLabel: Text = "over the level above:"
---
<OrderedList id={id}>
  <Each of={levels} as="l">
    <Item id="level" key={l.key}>
      <Label id="number">{levelLabel} {l.level}</Label>
      <Paragraph id="name">{l.system.name}</Paragraph>
      <If test={present(l.refines)}>
        <Paragraph id="refines">{refinesLabel} {l.refines}</Paragraph>
      </If>
      <If test={present(l.part)}>
        <Paragraph id="part">{partLabel} {l.part}</Paragraph>
      </If>
      <If test={present(l.increase)}>
        <Paragraph id="detail">{detailLabel} {l.fidelity.detail}, {addedLabel} {l.increase.detail}</Paragraph>
        <Else>
          <Paragraph id="own">{detailLabel} {l.fidelity.detail}</Paragraph>
        </Else>
      </If>
    </Item>
  </Each>
</OrderedList>
