---
summary: The parts of a machine; how many are built, for each part the parts it needs and the parts that need it, and the parts of a stock the page reads from its service, of which it shows the built ones alone.
args:
  parts: List<atlas::Part>
---
<Stack id="tally">
  <PageNav id="pages" label="Pages">
    <TextLink id="here" href="tally.html">Parts</TextLink>
    <TextLink id="stock" href="tally.html#tally.stock">Stock</TextLink>
  </PageNav>
  <Paragraph id="built">{count(parts.status, Built)} of {count(parts)} built</Paragraph>
  <Each of={parts} as="p">
    <Panel key={p.id} id="part">
      <PanelHeader id="head">
        <Subheading id="name">{p.name}</Subheading>
        <Paragraph id="needed">{count(parts.name, p.name)} of this name</Paragraph>
      </PanelHeader>
      <BulletList id="needs">
        <Each of={p.needs} as="n">
          <Item key={n.id} id="need">{n.name}</Item>
        </Each>
      </BulletList>
      <BulletList id="users">
        <Each of={parts} as="other">
          <If test={count(other.needs, p) > 0}>
            <Item key={other.id} id="user">{other.name}</Item>
          </If>
        </Each>
      </BulletList>
    </Panel>
  </Each>
  <Query source="stockList" as="stock" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="network: {reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
    <Panel id="stock">
      <Paragraph id="count">{count(stock.data.status, Built)} of {count(stock.data)} built</Paragraph>
      <BulletList id="ready">
        <Each of={stock.data} as="s">
          <If test={s.status == Built}>
            <Item key={s.name} id="ready">{s.name}</Item>
          </If>
        </Each>
      </BulletList>
    </Panel>
  </Query>
</Stack>
