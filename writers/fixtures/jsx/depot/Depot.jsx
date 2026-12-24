---
summary: Parcels on their way through a depot, each with its steps as a track, and the scans of a day, each with its time, how long it took and its result, and the trips of its vans as a table with figures, their totals and columns to sort by; those known when the page is built, and those the page reads from its service.
args:
  parcels: List<yard::Parcel>
  scans: List<yard::Scan>
  trips: List<yard::Trip>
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
  <Filtered id="vans">
    <Filter id="result" label="Result" facet="result">
      <FilterOption id="all">All</FilterOption>
      <FilterOption id="fine" value="Fine">Fine</FilterOption>
      <FilterOption id="damaged" value="Damaged">Damaged</FilterOption>
    </Filter>
    <DataTable id="trips">
      <TableCaption id="caption">Known trips</TableCaption>
      <TableRow id="head">
        <SortHeader id="name">Van</SortHeader>
        <SortHeader id="begun">Begun</SortHeader>
        <SortHeader id="stops">Stops</SortHeader>
        <SortHeader id="waited">Waited</SortHeader>
        <SortHeader id="load">Load</SortHeader>
        <SortHeader id="cost">Cost</SortHeader>
        <SortHeader id="result">Result</SortHeader>
      </TableRow>
      <Each of={trips} as="trip">
        <TableRow id="trip" key={trip.name}>
          <TableCell id="name">{trip.name}</TableCell>
          <TableCell id="begun"><ClockTime id="at" at={trip.begun}/></TableCell>
          <FigureCell id="stops" number={trip.stops}/>
          <DurationCell id="waited" duration={trip.waited}/>
          <FigureCell id="load" number={trip.load} unit="kg"/>
          <FigureCell id="cost" number={trip.cost} unit="cents" digits={2}/>
          <TableCell id="result"><Badge id="badge" facet="result" tone={trip.result} tones="Going=info, Fine=ok, Damaged=error, *=neutral">{trip.result}</Badge></TableCell>
        </TableRow>
      </Each>
      <TableRow id="total">
        <TableHeader id="name">Total</TableHeader>
        <EmptyCell id="begun"/>
        <SumCell id="stops"/>
        <SumCell id="waited"/>
        <LargestCell id="load" unit="kg"/>
        <SumCell id="cost" unit="cents" digits={2}/>
        <EmptyCell id="result"/>
      </TableRow>
    </DataTable>
  </Filtered>
  <Query source="parcelList" as="live">
    <Stack id="today">
      <FieldTable id="live" label="Parcels of today" emptyMessage="No parcels yet">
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
      <FieldTable id="scans" label="Scans of today" emptyMessage="No scans yet">
        <Each of={live.data.scans} as="scan">
          <Inline id="scan" key={scan.number}>
            <ClockTime id="when" at={scan.begun}/>
            <Paragraph id="what">{scan.what}</Paragraph>
            <Age id="age" since={scan.begun} until={scan.ended} asOf={live.data.at}/>
            <Badge id="result" tone={scan.result} tones="Going=info, Fine=ok, Damaged=error, *=neutral">{scan.result}</Badge>
          </Inline>
        </Each>
      </FieldTable>
      <DataTable id="vans" emptyMessage="No trips yet">
        <TableCaption id="caption">Trips of today</TableCaption>
        <TableRow id="head">
          <SortHeader id="name">Van</SortHeader>
          <SortHeader id="begun">Begun</SortHeader>
          <SortHeader id="stops">Stops</SortHeader>
          <SortHeader id="waited">Waited</SortHeader>
          <SortHeader id="load">Load</SortHeader>
          <SortHeader id="cost">Cost</SortHeader>
          <SortHeader id="result">Result</SortHeader>
        </TableRow>
        <Each of={live.data.trips} as="trip">
          <TableRow id="trip" key={trip.name}>
            <TableCell id="name">{trip.name}</TableCell>
            <TableCell id="begun"><ClockTime id="at" at={trip.begun}/></TableCell>
            <FigureCell id="stops" number={trip.stops}/>
            <DurationCell id="waited" duration={trip.waited}/>
            <FigureCell id="load" number={trip.load} unit="kg"/>
            <FigureCell id="cost" number={trip.cost} unit="cents" digits={2}/>
            <TableCell id="result"><Badge id="badge" facet="result" tone={trip.result} tones="Going=info, Fine=ok, Damaged=error, *=neutral">{trip.result}</Badge></TableCell>
          </TableRow>
        </Each>
        <TableRow id="total">
          <TableHeader id="name">Total</TableHeader>
          <EmptyCell id="begun"/>
          <SumCell id="stops"/>
          <SumCell id="waited"/>
          <LargestCell id="load" unit="kg"/>
          <SumCell id="cost" unit="cents" digits={2}/>
          <EmptyCell id="result"/>
        </TableRow>
      </DataTable>
    </Stack>
  </Query>
</Stack>
