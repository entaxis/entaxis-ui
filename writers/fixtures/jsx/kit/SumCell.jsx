---
summary: A cell of one of the last rows of a DataTable with the sum of the numbers or durations of its column in the rows that show. missingMessage stands beside it, filled with how many of them are unknown; without a known one it shows unknownMessage. The row hides while the table shows no other row.
args:
  id: Text
  unit: Option<Text>
  digits: Option<Natural>
  unknownMessage: Text = "unknown"
  missingMessage: Text = "{missing} unknown"
---
<Cell id={id} total="sum" unit={unit} digits={digits} unknownMessage={unknownMessage} missingMessage={missingMessage}/>
