---
summary: One input of an event as the control its type takes.
args:
  input: ui::ServiceInput
---
<Stack id="input">
  <If test={input.kind == Text}>
    <TextField id="text" name={input.name} label={input.name} required={false}>Text</TextField>
    <Else>
      <If test={input.kind == Natural}>
        <NaturalField id="natural" name={input.name} label={input.name}>A natural number</NaturalField>
        <Else>
          <If test={input.kind == Decimal}>
            <DecimalField id="decimal" name={input.name} label={input.name}>A decimal number, such as 12.5</DecimalField>
            <Else>
              <If test={input.kind == Duration}>
                <DurationField id="duration" name={input.name} label={input.name}>A duration with its unit ms, s, m or h, such as 90m</DurationField>
                <Else>
                  <If test={input.kind == Bool}>
                    <Checkbox id="bool" name={input.name}>{input.name}</Checkbox>
                    <Else>
                      <Choice id="member" name={input.name} label={input.name}>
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
</Stack>
