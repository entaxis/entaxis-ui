---
summary: A cell of a TableRow with how long something took, at the end of the cell; duration is in milliseconds. One the data does not have shows unknownMessage, never 0.
args:
  id: Text
  duration: Option<Natural>
  unknownMessage: Text = "unknown"
---
<Cell id={id} duration={duration} unknownMessage={unknownMessage}/>
