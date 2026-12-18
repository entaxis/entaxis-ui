---
summary: The report of a nightly run, its landmarks a banner with its title and a set of sections, its main content and a footer; headings of levels 1 to 6; a meter with its low and high part and best value and one without them; the errors by kind as ranked bars known when the page is built; and the slowest jobs as ranked bars the page reads from the run's API.
args:
  title: Text
---
<Stack id="report">
  <PageHeader id="top">
    <Heading id="title">{title}</Heading>
    <PageNav id="sections" label="Sections">
      <Paragraph id="list">Checks, time, errors and jobs</Paragraph>
    </PageNav>
  </PageHeader>
  <PageMain id="body">
    <SectionHeading id="checks" level={2}>Checks</SectionHeading>
    <Meter id="passed" label="Checks passed" value={46} min={0} max={50} low={40} high={48} optimum={50}>46 of 50</Meter>
    <SectionHeading id="time" level={3}>Time</SectionHeading>
    <Meter id="minutes" label="Minutes of the budget" value={34} min={0} max={60}>34 of 60 minutes</Meter>
    <SectionHeading id="errors" level={4}>Errors</SectionHeading>
    <RankedBars id="kinds" label="Errors by kind">
      <RankedBar id="timeout" value={42}>Timeout</RankedBar>
      <RankedBar id="refused" value={21}>Refused</RankedBar>
      <RankedBar id="parse" value={0}>Parse</RankedBar>
    </RankedBars>
    <SectionHeading id="jobs" level={5}>Jobs</SectionHeading>
    <Query source="reportJobs" as="run">
      <RankedBars id="slowest" label="Slowest jobs">
        <Each of={run.data} as="job">
          <RankedBar key={job.name} id="job" value={job.seconds}>{job.name}</RankedBar>
        </Each>
      </RankedBars>
    </Query>
    <SectionHeading id="notes" level={6}>Notes</SectionHeading>
    <Paragraph id="note">Times are in seconds.</Paragraph>
  </PageMain>
  <PageFooter id="end">
    <Paragraph id="made">Written by the nightly run</Paragraph>
  </PageFooter>
</Stack>
