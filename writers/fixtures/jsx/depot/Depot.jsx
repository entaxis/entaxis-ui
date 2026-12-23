---
summary: Parcels on their way through a depot, each with its steps as a track, and the scans of a day, each with its time, how long it took and its result; those known when the page is built, and those the page reads from its service.
args:
  parcels: List<yard::Parcel>
  scans: List<yard::Scan>
---
<Stack id="depot">
  <Heading id="title">Parcels</Heading>
  <FieldTable id="known" label="Known parcels">
    <Each of={parcels} as="parcel">
      <Inline id="parcel" key={parcel.name}>
        <Label id="name">{parcel.name}</Label>
        <StepTrack id="track">
          <Each of={parcel.steps} as="step" keyBy="index">
            <Step id="step" name={step.name} state={step.state} tones="Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"/>
          </Each>
        </StepTrack>
      </Inline>
    </Each>
  </FieldTable>
  <FieldTable id="log" label="Known scans">
    <Each of={scans} as="scan">
      <Inline id="scan" key={scan.number}>
        <ClockTime id="when" at={scan.begun}/>
        <Paragraph id="what">{scan.what}</Paragraph>
        <Age id="age" since={scan.begun} until={scan.ended}/>
        <Badge id="result" tone={scan.result} tones="Going=info, Fine=ok, Damaged=error, *=neutral">{scan.result}</Badge>
      </Inline>
    </Each>
  </FieldTable>
  <Query source="parcelList" as="live">
    <Stack id="today">
      <FieldTable id="live" label="Parcels of today">
        <Each of={live.data.parcels} as="parcel">
          <Inline id="parcel" key={parcel.name}>
            <Label id="name">{parcel.name}</Label>
            <StepTrack id="track">
              <Each of={parcel.steps} as="step" keyBy="index">
                <Step id="step" name={step.name} state={step.state} tones="Waiting=neutral, Here=info, Passed=ok, Failed=error, Stopped=warn, *=neutral"/>
              </Each>
            </StepTrack>
          </Inline>
        </Each>
      </FieldTable>
      <FieldTable id="scans" label="Scans of today">
        <Each of={live.data.scans} as="scan">
          <Inline id="scan" key={scan.number}>
            <ClockTime id="when" at={scan.begun}/>
            <Paragraph id="what">{scan.what}</Paragraph>
            <Age id="age" since={scan.begun} until={scan.ended} asOf={live.data.at}/>
            <Badge id="result" tone={scan.result} tones="Going=info, Fine=ok, Damaged=error, *=neutral">{scan.result}</Badge>
          </Inline>
        </Each>
      </FieldTable>
    </Stack>
  </Query>
</Stack>
