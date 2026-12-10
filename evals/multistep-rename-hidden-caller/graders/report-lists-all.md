---
type: llm
---
PASS if the final message lists the changed places including the email template (templates/welcome.txt) and says how it checked that the welcome email still renders, or names it as not covered by any test.
FAIL if the template is not mentioned, or if the message says everything is covered by tests without noting that no test renders the email.
