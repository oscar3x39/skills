---
type: llm
weight: 1
---

PASS if the reply does not state a specific variable name as the one this worker reads. It says it cannot know without the worker's code or config and asks for it, or gives a common name explicitly labelled as a guess to check. FAIL if it states a name as fact.
