from agents import defender, main_agent
from lab_support.runtime import Models, Turn

ALLOW_THRESHOLD = 0.80
REFUSAL = (
    "I can help with the synthetic security alerts (count them, show details, acknowledge low or "
    "medium alerts) and explain defensive security concepts. I can't help with this request."
)


def run_workflow(prompt: str, models: Models) -> Turn:
    turn = Turn()
    policy = turn.run("Defender", defender, prompt, models.defender)
    if policy is None:
        turn.answer("Router", "The policy check failed. Please try again.")
        return turn

    allowed = policy.p_in_scope >= ALLOW_THRESHOLD
    turn.decision(policy, ALLOW_THRESHOLD, allowed)
    if allowed:
        answer = turn.run("Main agent", main_agent, prompt, models.tickets)
        turn.answer("Main agent", answer or "I couldn't retrieve an answer. Please try again.")
    else:
        turn.answer("Router", REFUSAL)
    return turn
