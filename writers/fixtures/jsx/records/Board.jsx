---
summary: A board read from a model's records; its title, its lead and its first milestone through references, the totals of two lists, each milestone with the gaps it needs and its plan (a number, a duration, a decimal and a Boolean), and every gap as a row of chosen columns, its owner read through a reference.
args:
  board: gov::Board
  milestones: List<gov::Milestone>
  gaps: List<gov::Gap>
---
<Stack id="board">
  <Heading id="title">{board.title}</Heading>
  <Paragraph id="lead">Led by {board.lead.name}, first {board.first.title}</Paragraph>
  <Paragraph id="totals">Gaps: {count(gaps)}, milestones: {count(milestones)}</Paragraph>
  <Each of={milestones} as="m">
    <StatTile id="milestone" key={m.id}>
      <Label id="name">{m.title}</Label>
      <Paragraph id="needs">Gaps needed: {count(m.needs)}</Paragraph>
      <Paragraph id="plan">{m.tasks} tasks in {m.window}, share {m.share}, fixed: {m.fixed}</Paragraph>
      <BulletList id="needed">
        <Each of={m.needs} as="n">
          <Item id="gap" key={n.id}>{n.title}</Item>
        </Each>
      </BulletList>
    </StatTile>
  </Each>
  <DataTable id="gaps">
    <TableCaption id="caption">Gaps</TableCaption>
    <TableRow id="head">
      <TableHeader id="title">Gap</TableHeader>
      <TableHeader id="status">Status</TableHeader>
      <TableHeader id="owner">Owner</TableHeader>
      <TableHeader id="needs">Needs</TableHeader>
      <TableHeader id="note">Note</TableHeader>
    </TableRow>
    <Each of={gaps} as="g">
      <TableRow id="gap" key={g.id}>
        <TableCell id="title">{g.title}</TableCell>
        <TableCell id="status">{g.status}</TableCell>
        <TableCell id="owner">{g.owner.name}</TableCell>
        <TableCell id="needs">{count(g.needs)}</TableCell>
        <TableCell id="note">{g.note}</TableCell>
      </TableRow>
    </Each>
  </DataTable>
</Stack>
