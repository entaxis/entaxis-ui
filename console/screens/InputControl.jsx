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
</Stack>
