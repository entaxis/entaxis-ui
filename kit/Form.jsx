---
summary: A form that submits the action its call binds with onSubmit, in the scope its call names with as; its content gives its fields and a SubmitButton and may show the scope's answer and error, and the messages of a failed submission name its status, code, reason or detail, or the method and path its recorded answers do not answer.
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
  unrecordedMessage: Text = "not recorded: {method} {path}"
  children: html
---
<Column id={id} role="group" control="Form" variant="kit-form" label={label} httpMessage={httpMessage} httpTextMessage={httpTextMessage} httpEmptyMessage={httpEmptyMessage} networkMessage={networkMessage} answerMessage={answerMessage} inputMessage={inputMessage} timeoutMessage={timeoutMessage} unrecordedMessage={unrecordedMessage}>{children}</Column>
