---
summary: Every message the runtime shows, in German - the entries a natural, a decimal and a duration field do not take, the names of the parts of a list, a map and an option, a value an entry lacks, a key given twice, the failures of a read and of a form - and a label filled when the page is built.
args:
  title: Text
  steps: Text = "Schritte"
  partLabel: Text = "{label} (Teil)"
---
<Stack id="messages">
  <Heading id="title">{title}</Heading>
  <Query source="entries" as="list" httpMessage="Lesen mit Status {status} abgewiesen, {code}: {error}" httpTextMessage="Lesen mit Status {status} abgewiesen: {text}" httpEmptyMessage="Lesen mit Status {status} ohne Antworttext abgewiesen" networkMessage="Netzwerk nicht erreichbar: {reason}" answerMessage="Antwort unlesbar: {detail}" inputMessage="Anfrage nicht gebaut: {detail}">
    <Stack id="live">
      <If test={list.phase == Failed}>
        <AccessNotice id="read-error">Lesen fehlgeschlagen: {list.error}</AccessNotice>
      </If>
    </Stack>
  </Query>
  <Column id="form" role="group" control="Form" variant="kit-form" label="Formular" as="form" onSubmit={sendEntries(args: form.draft)} httpMessage="Senden mit Status {status} abgewiesen, {code}: {error}" httpTextMessage="Senden mit Status {status} abgewiesen: {text}" httpEmptyMessage="Senden mit Status {status} ohne Antworttext abgewiesen" networkMessage="Netzwerk nicht erreichbar: {reason}" answerMessage="Antwort unlesbar: {detail}" inputMessage="Eingabe nicht gesendet: {detail}" timeoutMessage="Keine Antwort; der Ausgang ist unbekannt" unknownMessage="Es ist nicht bekannt, ob die Anfrage gewirkt hat; vor dem nächsten Senden den Stand prüfen" repeatedMessage="Die Anfrage von vorhin ist beantwortet">
    <NaturalField id="anzahl" name="anzahl" label="Anzahl" aboveMessage="{label}: {entry} liegt über {limit}">Eine natürliche Zahl</NaturalField>
    <DecimalField id="betrag" name="betrag" label="Betrag" emptyMessage="{label}: keine Dezimalzahl angegeben" negativeMessage="{label}: {entry} ist negativ" malformedMessage="{label}: {entry} ist keine Dezimalzahl" fractionMessage="{label}: {entry} hat mehr als {digits} Nachkommastellen" aboveMessage="{label}: {entry} liegt über {limit}">Eine Dezimalzahl, etwa 12.5</DecimalField>
    <DurationField id="dauer" name="dauer" label="Dauer" emptyMessage="{label}: keine Dauer angegeben" negativeMessage="{label}: {entry} ist negativ" malformedMessage="{label}: {entry} ist keine Dauer mit Einheit" aboveMessage="{label}: {entry} liegt über {limit}">Eine Dauer mit Einheit, etwa 90m</DurationField>
    <ListField id="schritte" name="schritte" label={steps} addLabel="Schritt hinzufügen" removeLabel="Schritt entfernen" itemMessage="{label}, Eintrag {position}" missingMessage="{label}: kein Wert angegeben">
      <DecimalField id="schritt" name="item" label={partLabel(label: steps)} emptyMessage="{label}: keine Dezimalzahl angegeben" negativeMessage="{label}: {entry} ist negativ" malformedMessage="{label}: {entry} ist keine Dezimalzahl" fractionMessage="{label}: {entry} hat mehr als {digits} Nachkommastellen" aboveMessage="{label}: {entry} liegt über {limit}">Ein Schritt</DecimalField>
    </ListField>
    <MapField id="bestand" name="bestand" label="Bestand" addLabel="Artikel hinzufügen" removeLabel="Artikel entfernen" keyMessage="{label}, Schlüssel {position}" valueMessage="{label}, Wert {position}" missingMessage="{label}: kein Wert angegeben" duplicateMessage="{label}: der Schlüssel {key} steht doppelt, in den Einträgen {earlier} und {later}">
      <TextField id="artikel" name="key" label="Artikel" required={false}>Ein Artikel</TextField>
      <NaturalField id="menge" name="value" label="Menge" aboveMessage="{label}: {entry} liegt über {limit}">Eine Menge</NaturalField>
    </MapField>
    <OptionalField id="notiz" name="notiz" label="Notiz" valueMessage="{label}, Wert" missingMessage="{label}: kein Wert angegeben">
      <DurationField id="frist" name="value" label="Frist" emptyMessage="{label}: keine Dauer angegeben" negativeMessage="{label}: {entry} ist negativ" malformedMessage="{label}: {entry} ist keine Dauer mit Einheit" aboveMessage="{label}: {entry} liegt über {limit}">Eine Frist</DurationField>
    </OptionalField>
    <SubmitButton id="senden">Senden</SubmitButton>
    <Stack id="answer">
      <If test={form.phase == Failed}>
        <If test={form.note != ""}>
          <AccessNotice id="unknown">{form.note} ({form.error})</AccessNotice>
          <Else>
            <AccessNotice id="failed">Senden fehlgeschlagen: {form.error}</AccessNotice>
          </Else>
        </If>
      </If>
    </Stack>
  </Column>
</Stack>
