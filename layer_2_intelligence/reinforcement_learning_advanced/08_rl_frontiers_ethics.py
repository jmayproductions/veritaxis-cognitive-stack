# rl_frontiers_ethics.py

class SafeActionWrapper(Agent):
    """
    Wraps an agent to block unsafe actions based on constraints.
    """
    def __init__(self, base_agent: Agent, risk_checker):
        self.base_agent = base_agent
        self.risk_checker = risk_checker

    def select_action(self, state):
        action = self.base_agent.select_action(state)
        if self.risk_checker(state, action):
            return action
        else:
            return self._fallback_action(state)

    def update(self, *args, **kwargs):
        self.base_agent.update(*args, **kwargs)

    def _fallback_action(self, state):
        # Replace with a safe default (e.g., no-op)
        return 0


def fairness_reward_modifier(base_reward, state, action):
    """
    Penalize reward if action introduces measurable bias (domain-specific).
    """
    if _is_biased_decision(state, action):
        return base_reward - 1.0
    return base_reward


def _is_biased_decision(state, action):
    # Example placeholder: penalize if action correlates with protected attribute
    return 'protected_group' in state and action in [1, 2]  # domain-specific logic


class AuditLogger:
    """
    Logs agent behavior for external review and accountability.
    """
    def __init__(self):
        self.log = []

    def record(self, state, action, reward):
        self.log.append({"state": state, "action": action, "reward": reward})

    def export(self):
        return self.log


class RegulatedActionAgent(Agent):
    """
    Restricts agent action space dynamically based on policy or law.
    """
    def __init__(self, base_agent: Agent, mask_func):
        self.base_agent = base_agent
        self.mask_func = mask_func

    def select_action(self, state):
        legal_actions = self.mask_func(state)
        action = self.base_agent.select_action(state)
        if action in legal_actions:
            return action
        return random.choice(legal_actions)

    def update(self, *args, **kwargs):
        self.base_agent.update(*args, **kwargs)