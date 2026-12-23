---
summary: A cell of one of the last rows of a DataTable with the largest of the numbers or durations of its column in the rows that show, for what does not add up, such as a level. largestMessage stands below it, so that nobody reads it as a sum, and missingMessage, filled with how many of them are unknown; without a known one it shows unknownMessage.
args:
  id: Text
  unit: Option<Text>
  digits: Option<Natural>
  unknownMessage: Text = "unknown"
  missingMessage: Text = "{missing} unknown"
  largestMessage: Text = "largest"
---
<Cell id={id} total="largest" unit={unit} digits={digits} unknownMessage={unknownMessage} missingMessage={missingMessage} largestMessage={largestMessage}/>
