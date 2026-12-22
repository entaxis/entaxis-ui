---
summary: The parcels of an invented harbour, each with its note, and a form that closes the day; the page shows the answers recorded with it, says which note was not recorded, and shows the times it measured of itself.
---
<Stack id="recorded">
  <Heading id="title">Parcels</Heading>
  <Query source="parcelList" as="parcels">
    <Collection id="parcels" label="Parcels">
      <Each of={parcels.data} as="parcel">
        <Stack key={parcel.id} id="parcel">
          <Paragraph id="to">{parcel.id} to {parcel.to}</Paragraph>
          <Query source="parcelNote" id={parcel.id} as="note" httpMessage="HTTP {status}: {code}: {error}" httpTextMessage="HTTP {status}: {text}" httpEmptyMessage="HTTP {status}" networkMessage="{reason}" answerMessage="bad answer: {detail}" inputMessage="bad input: {detail}">
            <Stack id="about">
              <If test={note.phase == Ready}>
                <Paragraph id="note">{note.data.text}</Paragraph>
              </If>
              <If test={note.phase == Failed}>
                <AccessNotice id="missing">{note.error}</AccessNotice>
              </If>
            </Stack>
          </Query>
        </Stack>
      </Each>
    </Collection>
  </Query>
  <Form id="close" label="Close the day" as="close" onSubmit={parcelClose()}>
    <SubmitButton id="go" variant="secondary">Close the day</SubmitButton>
    <If test={close.phase == Failed}>
      <AccessNotice id="refused">{close.error}</AccessNotice>
    </If>
  </Form>
  <Query source="pageTimes" as="times">
    <KpiRow id="times">
      <Kpi id="load">
        <KpiValue id="value">{times.data.load}</KpiValue>
        <KpiUnit id="unit">ms</KpiUnit>
        <KpiLabel id="label">Load</KpiLabel>
      </Kpi>
      <Kpi id="first">
        <KpiValue id="value">{times.data.firstRender}</KpiValue>
        <KpiUnit id="unit">ms</KpiUnit>
        <KpiLabel id="label">First render</KpiLabel>
      </Kpi>
      <Kpi id="last">
        <KpiValue id="value">{times.data.lastRender}</KpiValue>
        <KpiUnit id="unit">ms</KpiUnit>
        <KpiLabel id="label">Last render</KpiLabel>
      </Kpi>
      <Kpi id="renders">
        <KpiValue id="value">{times.data.renders}</KpiValue>
        <KpiLabel id="label">Renders</KpiLabel>
      </Kpi>
    </KpiRow>
  </Query>
</Stack>
