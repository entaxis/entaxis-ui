---
summary: One input of an event as the control its type takes, labelled label; a part of an option, a list or a map is labelled by the message valueLabel, itemLabel or keyLabel with the label of the input that holds it.
args:
  input: ui::ServiceInput
  label: Text
  itemLabel: Text = "{label} item"
  keyLabel: Text = "{label} key"
  valueLabel: Text = "{label} value"
---
<Stack id="input">
  <If test={input.kind == Text}>
    <TextField id="text" name={input.name} label={label} required={false}>Text</TextField>
    <Else>
      <If test={input.kind == Natural}>
        <NaturalField id="natural" name={input.name} label={label}>A natural number</NaturalField>
        <Else>
          <If test={input.kind == Decimal}>
            <DecimalField id="decimal" name={input.name} label={label}>A decimal number, such as 12.5</DecimalField>
            <Else>
              <If test={input.kind == Duration}>
                <DurationField id="duration" name={input.name} label={label}>A duration with its unit ms, s, m or h, such as 90m</DurationField>
                <Else>
                  <If test={input.kind == Bool}>
                    <Checkbox id="bool" name={input.name}>{label}</Checkbox>
                    <Else>
                      <If test={input.kind == Optional}>
                        <OptionalField id="optional" name={input.name} label={label}>
                          <Each of={input.parts} as="part">
                            <InputControl key={part.name} input={part} label={valueLabel(label: label)} />
                          </Each>
                        </OptionalField>
                        <Else>
                          <If test={input.kind == List}>
                            <ListField id="list" name={input.name} label={label}>
                              <Each of={input.parts} as="part">
                                <InputControl key={part.name} input={part} label={itemLabel(label: label)} />
                              </Each>
                            </ListField>
                            <Else>
                              <If test={input.kind == Map}>
                                <MapField id="map" name={input.name} label={label}>
                                  <Each of={input.parts} as="part">
                                    <Stack id="part" key={part.name}>
                                      <If test={part.name == "key"}>
                                        <InputControl input={part} label={keyLabel(label: label)} />
                                        <Else>
                                          <InputControl input={part} label={valueLabel(label: label)} />
                                        </Else>
                                      </If>
                                    </Stack>
                                  </Each>
                                </MapField>
                                <Else>
                                  <Choice id="member" name={input.name} label={label} closedSet={input.closedSet}>
                                    <Each of={input.members} as="member">
                                      <Option id="option" key={member} value={member}>{member}</Option>
                                    </Each>
                                  </Choice>
                                </Else>
                              </If>
                            </Else>
                          </If>
                        </Else>
                      </If>
                    </Else>
                  </If>
                </Else>
              </If>
            </Else>
          </If>
        </Else>
      </If>
    </Else>
  </If>
</Stack>
