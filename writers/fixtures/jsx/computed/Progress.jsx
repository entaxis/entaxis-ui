---
summary: The progress a unit in Spec 0.3 computes; its stored values, a figure, a value that may be absent, the ranked list of the open gaps and a row for each gap with a computed column; and the figure and the text of a system of entaxis:systems/2.
args:
  progress: gov::Progress
  effort: work::Effort
---
<Stack id="progress">
  <Heading id="title">{progress.title}</Heading>
  <Paragraph id="plan">Share {progress.share}, every {progress.window}, frozen: {progress.frozen}, in {progress.phase}</Paragraph>
  <Paragraph id="figures">{progress.open} open, {count(progress.next)} ranked</Paragraph>
  <Paragraph id="effort">{effort.total} hours by {effort.names}</Paragraph>
  <If test={present(progress.blocked)}>
    <Paragraph id="blocked">Blocked: {progress.blocked.title}</Paragraph>
    <Else>
      <Paragraph id="free">Nothing is blocked</Paragraph>
    </Else>
  </If>
  <NumberedList id="next">
    <Each of={progress.next} as="g">
      <Item id="gap" key={g.id}>{g.title}</Item>
    </Each>
  </NumberedList>
  <DataTable id="rows">
    <TableCaption id="caption">Gaps</TableCaption>
    <TableRow id="head">
      <TableHeader id="title">Gap</TableHeader>
      <TableHeader id="owner">Owner</TableHeader>
      <TableHeader id="status">Status</TableHeader>
      <TableHeader id="weight">Weight</TableHeader>
      <TableHeader id="needs">Needs</TableHeader>
      <TableHeader id="note">Note</TableHeader>
      <TableHeader id="ready">Ready</TableHeader>
    </TableRow>
    <Each of={progress.rows} as="r" keyBy="index">
      <TableRow id="gap">
        <TableCell id="title">{r.gap.title}</TableCell>
        <TableCell id="owner">{r.gap.owner.name}</TableCell>
        <TableCell id="status">{r.gap.status}</TableCell>
        <TableCell id="weight">{r.gap.weight}</TableCell>
        <TableCell id="needs">{count(r.gap.needs)}</TableCell>
        <TableCell id="note">{r.gap.note}</TableCell>
        <TableCell id="ready">{r.ready}</TableCell>
      </TableRow>
    </Each>
  </DataTable>
</Stack>
