---
summary: A list and a map whose buttons name what they add and remove in German, and a list whose buttons keep the kit's texts; the title keeps its default when the page gives none.
args:
  title: Text = "Labels"
---
<Stack id="labels">
  <Heading id="title">{title}</Heading>
  <ListField id="steps" name="steps" label="Schritte" addLabel="Schritt hinzufügen" removeLabel="Schritt entfernen">
    <TextField id="step" name="item" label="Schritt" required={false}>Ein Schritt</TextField>
  </ListField>
  <MapField id="stock" name="stock" label="Bestand" addLabel="Artikel hinzufügen" removeLabel="Artikel entfernen">
    <TextField id="article" name="key" label="Artikel" required={false}>Ein Artikel</TextField>
    <NaturalField id="count" name="value" label="Anzahl">Eine Anzahl</NaturalField>
  </MapField>
  <ListField id="notes" name="notes" label="Notes">
    <TextField id="note" name="item" label="Note" required={false}>A note</TextField>
  </ListField>
</Stack>
