---
summary: A form that submits the action its call binds with onSubmit, in the scope its call names with as, or with onChange in place of onSubmit sends it as the person changes an entry, one request at a time and the last change always; its content gives its fields and a SubmitButton and may show the scope's answer, error and note, and the messages of a failed submission name its status, code, reason or detail.
args:
  id: Text
  label: Text
  httpMessage: Text = "HTTP {status}: {code}: {error}"
  httpTextMessage: Text = "HTTP {status}: {text}"
  httpEmptyMessage: Text = "HTTP {status}"
  networkMessage: Text = "network: {reason}"
  answerMessage: Text = "bad answer: {detail}"
  inputMessage: Text = "bad input: {detail}"
  timeoutMessage: Text = "no answer; the outcome is unknown"
  unknownMessage: Text = "It is not known whether the request took effect; check the state before you send it again"
  repeatedMessage: Text = "The request from before was answered"
  children: html
---
<Column id={id} role="group" control="Form" variant="kit-form" label={label} httpMessage={httpMessage} httpTextMessage={httpTextMessage} httpEmptyMessage={httpEmptyMessage} networkMessage={networkMessage} answerMessage={answerMessage} inputMessage={inputMessage} timeoutMessage={timeoutMessage} unknownMessage={unknownMessage} repeatedMessage={repeatedMessage}>{children}</Column>
