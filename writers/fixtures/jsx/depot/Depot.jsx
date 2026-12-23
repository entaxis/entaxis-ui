---
summary: Parcels on their way through a depot, each with its steps as a track; four known when the page is built, and those the page reads from its service.
args:
  parcels: List<yard::Parcel>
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
  <Query source="parcelList" as="live">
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
  </Query>
</Stack>
