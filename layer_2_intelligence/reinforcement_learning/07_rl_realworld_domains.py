# rl_realworld_domains.py

class FinancialTradingEnv(Environment):
    """
    Simulated trading environment for RL agents.
    """
    def __init__(self, historical_data):
        self.data = historical_data
        self.timestep = 0
        self.balance = 10000.0
        self.position = 0

    def reset(self):
        self.timestep = 0
        self.balance = 10000.0
        self.position = 0
        return self._get_state()

    def step(self, action: int):
        price = self.data[self.timestep]
        reward = 0
        if action == 1:
            self.position += 1
            self.balance -= price
        elif action == 2 and self.position > 0:
            self.position -= 1
            self.balance += price
            reward = price - self.data[self.timestep - 1]
        self.timestep += 1
        done = self.timestep >= len(self.data)
        return self._get_state(), reward, done, {}

    def _get_state(self):
        return {
            "price": self.data[self.timestep],
            "balance": self.balance,
            "position": self.position
        }

    def get_possible_actions(self, state):
        return [0, 1, 2]


class PatientTreatmentEnv(Environment):
    """
    Simulated patient environment for personalized treatment planning.
    """
    def __init__(self, patient_profile):
        self.profile = patient_profile
        self.state = self._reset_state()

    def reset(self):
        self.state = self._reset_state()
        return self.state

    def step(self, action):
        self._apply_treatment(action)
        reward = self._calculate_health_reward()
        done = self._check_termination()
        return self.state, reward, done, {}

    def get_possible_actions(self, state):
        return list(range(5))

    def _reset_state(self):
        return {
            "blood_pressure": 130,
            "heart_rate": 80,
            "disease_stage": 1
        }

    def _apply_treatment(self, action):
        self.state["blood_pressure"] -= action * 2
        self.state["disease_stage"] += 1 if action == 4 else 0

    def _calculate_health_reward(self):
        if 120 <= self.state["blood_pressure"] <= 130:
            return 1.0
        return -0.5

    def _check_termination(self):
        return self.state["disease_stage"] > 3


def deploy_rl_agent(agent: Agent, env: Environment, max_episodes=100):
    stats = []
    for ep in range(max_episodes):
        state = env.reset()
        done = False
        total_reward = 0
        while not done:
            action = agent.select_action(state)
            next_state, reward, done, _ = env.step(action)
            agent.update(state, action, reward, next_state, done)
            state = next_state
            total_reward += reward
        stats.append(total_reward)
    return stats