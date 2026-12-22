---
summary: Two actors in one page, each with its own read and form, both sent to the one program run the page holds, so a post of one shows in the other.
args:
  title: Text = "Actors"
---
<Stack id="actors">
  <Heading id="title">{title}</Heading>
  <Actor id="actor-a" name="Actor A" />
  <Actor id="actor-b" name="Actor B" />
</Stack>
