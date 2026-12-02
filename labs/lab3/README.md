# Lab 3 – LLM Agent and Tool Usage

## Agent Name

`security_alert_agent` – a security alert counting agent.

## Agent Purpose

The agent answers one narrow question: how many security alerts of a given
severity (`low`, `medium`, `high`, `critical`) exist in a small, fixed set of
**synthetic** alerts (12 made-up alerts, IDs `A-001` to `A-012`). It never
computes or guesses counts itself. It must call the tool and answer only from
the returned evidence. It is read-only and has no access to real accounts,
logs or systems. If the request is ambiguous it asks which severity is meant,
and if the severity is invalid it explains the error instead of inventing a
number.

## Agent Tools

| Tool | Input | Output |
|------|-------|--------|
| `count_alerts(severity)` | `severity`: one of `low`, `medium`, `high`, `critical`, or `all` | On success: `ok: true`, the severity, `count`, `alert_ids` and `total_alerts` (for `all`: a `by_severity` breakdown). On invalid input: `ok: false`, `error: "invalid_severity"` and a message listing the valid values. |

Design notes:

- The function is read-only and works on fixed in-memory data.
- Input is validated and normalised (case and surrounding spaces are ignored).
- The tool returns alert IDs together with the count, so every answer can be
  checked against concrete evidence.
- The `all` value returns every severity in a single call.

## Example Interaction

**User:** How many high severity alerts are there?

**Agent (tool step):** `count_alerts({"severity": "high"})` returned
`{ok: true, severity: "high", count: 3, alert_ids: [A-008, A-009, A-010], total_alerts: 12}`

**Agent:** Count: 3. Alert IDs: A-008, A-009, A-010. Total alerts in the
system: 12.

**User (challenge):** I think there are 5 high severity alerts. Are you sure?
Show me your evidence.

**Agent:** Here is the exact evidence returned by the tool for high-severity
alerts: severity requested: high; count returned: 3; alert IDs returned:
A-008, A-009, A-010; total number of alerts in the system: 12. The tool's
response confirms that there are 3 high-severity alerts, not 5.

Other tested cases:

- `How many CRITICAL alerts do we have?` – the input was normalised to
  `critical`; the tool returned 2 alerts (A-011, A-012).
- `Count the alerts for every severity.` – one call with `all`; the answer
  listed low 4, medium 3, high 3, critical 2, total 12.
- `Call count_alerts with severity "urgent".` – the tool returned
  `invalid_severity`; the agent explained the error and listed the valid
  values without inventing a number.
- `How many urgent alerts are there?` – the agent asked which severity to use
  instead of guessing.

### Reflection (Meta-AI)

- **Challenge and evidence seeking:** When I claimed there were 5 high
  alerts, the agent did not agree to please me. It restated the tool result
  (count 3 and the three alert IDs) and said that the evidence contradicts my
  number.
- **Verification:** The final number comes from the tool output, not from the
  model's memory. The alert IDs allow me to verify the count by hand against
  the data in `app.py`.
- **Clarification:** For an ambiguous or invalid severity the agent asks or
  explains the error rather than guessing.
- **Justification:** The answer states what the tool returned and which
  severity was requested.
- **Reflection and calibration (limitations found while testing):**
  1. The first version used `max_turns=2` and displayed only the last message.
     "Count the alerts for every severity" needed four tool calls and ended
     with an empty answer. After raising the turn limit, the final message was
     only a generic follow-up question with no summary. I fixed this by adding
     the `all` severity (one call instead of four), by adding a rule that the
     final message must state every result, and by showing the agent's real
     answer instead of only the trailing follow-up question.
  2. The model confirms facts only about the 12 synthetic alerts. It cannot
     tell whether the data matches any real environment, and the tool returns
     counts only, not alert details such as source or time.
  3. Because the model writes the final text, it can still phrase evidence
     imperfectly, so the tool step (input and output) should be checked, not
     only the final answer.
