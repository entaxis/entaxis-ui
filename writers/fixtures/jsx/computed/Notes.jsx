---
summary: The notes of a board, which its unit reads from a file of data and puts unchanged into a record.
args:
  board: board::Board
---
<Stack id="board">
  <Heading id="name">{board.view.name}</Heading>
  <Each of={board.view.notes} as="note" keyBy="index">
    <Paragraph id="word">{note.word}</Paragraph>
  </Each>
</Stack>
