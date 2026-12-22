---
summary: The button that runs the scenario of its row; it stands in no form, so it sends the action itself.
args:
  id: Text
  scenario: Text
  label: Text
  children: html
---
<Text id={id} role="button" control="ActionButton" variant="kit-submit" emphasis="secondary" label={label} onPress={runScenario(scenario: scenario)}>{children}</Text>
