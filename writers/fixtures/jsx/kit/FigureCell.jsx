---
summary: A cell of a TableRow with a number of its column, at the end of the cell with its thousands apart, so numbers below one another compare; digits is how many stand after its point, as many as it has without it. A number the data does not have shows unknownMessage, never 0.
args:
  id: Text
  number: Option<Value>
  unit: Option<Text>
  digits: Option<Natural>
  unknownMessage: Text = "unknown"
---
<Cell id={id} number={number} unit={unit} digits={digits} unknownMessage={unknownMessage}/>
