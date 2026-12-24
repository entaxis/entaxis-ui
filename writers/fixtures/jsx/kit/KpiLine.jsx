---
summary: The past of a Kpi as a quiet line behind its number, drawn of points in time with a number each; a point without a value is a gap. Its text for a reader without the line is pastMessage, filled with the first, last, lowest and highest value; without a value there is no line and no text.
args:
  id: Text
  points: List<ui::Point>
  pastMessage: Text = "First {first}, last {last}, lowest {lowest}, highest {highest}"
---
<Line id={id} points={points} variant="kit-kpi-line" pastMessage={pastMessage}/>
