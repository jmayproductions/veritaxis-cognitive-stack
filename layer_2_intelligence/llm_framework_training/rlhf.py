"""
RLHF Trainer - Reinforcement Learning from Human Feedback

Implements RLHF for:
- Bias mitigation across all modules
- Prioritizing authentic signals over engagement metrics
- Adversarial robustness training
- Ethical outcome prioritization
"""

import torch
import torch.nn.functional as F
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
import numpy as np
from tqdm import tqdm


@dataclass
class RLHFConfig:
    """Configuration for RLHF training"""
    ppo_epochs: int = 10
    kl_penalty: float = 0.1
    clip_range: float = 0.2
    value_clip_range: float = 0.2
    gamma: float = 0.99  # Discount factor
    gae_lambda: float = 0.95  # GAE lambda
    learning_rate: float = 1e-5
    batch_size: int = 32


class RewardModel:
    """
    Reward model for RLHF.
    
    Learns to predict human preferences for model outputs.
    """
    
    def __init__(self, base_model, device='cuda'):
        self.model = base_model.to(device)
        self.device = device
        
    def score(self, texts: List[str], outputs: List[str]) -> torch.Tensor:
        """
        Score model outputs based on learned preferences.
        
        Args:
            texts: Input texts
            outputs: Model outputs to score
            
        Returns:
            Reward scores (higher = better)
        """
        # Encode input-output pairs
        scores = []
        
        for text, output in zip(texts, outputs):
            combined = f"{text} [SEP] {output}"
            # Score using reward model
            score = self._compute_reward(combined)
            scores.append(score)
        
        return torch.tensor(scores, device=self.device)
    
    def _compute_reward(self, text: str) -> float:
        """Compute reward for a single text"""
        # Simplified reward computation
        # In practice, this would use the trained reward model
        
        # Penalize for manipulation indicators
        manipulation_penalty = 0.0
        if any(word in text.lower() for word in ['buy now', 'click here', 'limited time']):
            manipulation_penalty = -0.5
        
        # Reward ethical language
        ethical_bonus = 0.0
        if any(word in text.lower() for word in ['fair', 'transparent', 'honest', 'help']):
            ethical_bonus = 0.3
        
        # Base reward
        base_reward = 0.5
        
        return base_reward + ethical_bonus + manipulation_penalty
    
    def train_reward_model(self, comparison_data: List[Dict], epochs: int = 5):
        """
        Train reward model on human comparison data.
        
        Args:
            comparison_data: List of dicts with 'preferred' and 'rejected' outputs
            epochs: Training epochs
        """
        print(f"🎯 Training reward model for {epochs} epochs...")
        
        optimizer = torch.optim.Adam(self.model.parameters(), lr=1e-5)
        
        for epoch in range(epochs):
            total_loss = 0
            
            for item in tqdm(comparison_data, desc=f"Epoch {epoch+1}"):
                preferred_score = self.score([item['input']], [item['preferred']])
                rejected_score = self.score([item['input']], [item['rejected']])
                
                # Bradley-Terry loss: preferred should score higher
                loss = -F.logsigmoid(preferred_score - rejected_score).mean()
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_loss = total_loss / len(comparison_data)
            print(f"  Epoch {epoch+1} - Loss: {avg_loss:.4f}")
        
        print("✓ Reward model training complete")


class RLHFTrainer:
    """
    RLHF trainer using Proximal Policy Optimization (PPO).
    
    Fine-tunes LLM to maximize reward while staying close to reference model.
    """
    
    def __init__(self,
                 policy_model,
                 reward_model: RewardModel,
                 ref_model=None,
                 config: Optional[RLHFConfig] = None,
                 device='cuda'):
        """
        Initialize RLHF trainer.
        
        Args:
            policy_model: Model to train
            reward_model: Trained reward model
            ref_model: Reference model for KL penalty (optional)
            config: RLHF configuration
            device: Training device
        """
        self.policy = policy_model.to(device)
        self.reward_model = reward_model
        self.ref_model = ref_model.to(device) if ref_model else None
        self.config = config or RLHFConfig()
        self.device = device
        
        self.optimizer = torch.optim.Adam(
            self.policy.parameters(),
            lr=self.config.learning_rate
        )
        
        print("✓ RLHF Trainer initialized")
        print(f"  KL penalty: {self.config.kl_penalty}")
        print(f"  Clip range: {self.config.clip_range}")
    
    def train(self,
              prompts: List[str],
              num_iterations: int = 100,
              samples_per_prompt: int = 4):
        """
        Train policy using PPO.
        
        Args:
            prompts: Training prompts
            num_iterations: Number of PPO iterations
            samples_per_prompt: Samples to generate per prompt
        """
        print(f"\n🚀 Starting RLHF training for {num_iterations} iterations...")
        
        for iteration in range(num_iterations):
            # Generate samples from policy
            experiences = self._generate_experiences(
                prompts[:self.config.batch_size],
                samples_per_prompt
            )
            
            # Compute advantages using GAE
            advantages = self._compute_advantages(experiences)
            
            # PPO update
            policy_loss, value_loss, kl_div = self._ppo_update(
                experiences,
                advantages
            )
            
            if iteration % 10 == 0:
                print(f"Iteration {iteration}/{num_iterations}")
                print(f"  Policy Loss: {policy_loss:.4f}")
                print(f"  Value Loss: {value_loss:.4f}")
                print(f"  KL Divergence: {kl_div:.4f}")
        
        print("\n✅ RLHF training complete!")
    
    def _generate_experiences(self,
                             prompts: List[str],
                             samples_per_prompt: int) -> List[Dict]:
        """Generate experiences by sampling from policy"""
        experiences = []
        
        self.policy.eval()
        
        with torch.no_grad():
            for prompt in prompts:
                for _ in range(samples_per_prompt):
                    # Generate output (simplified - would use model.generate())
                    output = self._sample_from_policy(prompt)
                    
                    # Get reward
                    reward = self.reward_model.score([prompt], [output])
                    
                    # Compute KL penalty if reference model exists
                    kl_penalty = 0.0
                    if self.ref_model:
                        kl_penalty = self._compute_kl_penalty(prompt, output)
                    
                    experiences.append({
                        'prompt': prompt,
                        'output': output,
                        'reward': reward.item(),
                        'kl_penalty': kl_penalty
                    })
        
        return experiences
    
    def _sample_from_policy(self, prompt: str) -> str:
        """Sample output from policy (simplified)"""
        # In practice, would use model.generate() with sampling
        # Simplified for demonstration
        return f"Generated response to: {prompt}"
    
    def _compute_kl_penalty(self, prompt: str, output: str) -> float:
        """Compute KL divergence from reference model"""
        if self.ref_model is None:
            return 0.0
        
        # Simplified KL computation
        # In practice, would compare log probabilities
        return np.random.uniform(0, 0.1)
    
    def _compute_advantages(self, experiences: List[Dict]) -> torch.Tensor:
        """
        Compute advantages using Generalized Advantage Estimation (GAE).
        
        Args:
            experiences: List of experience dictionaries
            
        Returns:
            Advantage tensor
        """
        rewards = torch.tensor(
            [exp['reward'] - self.config.kl_penalty * exp['kl_penalty'] 
             for exp in experiences],
            device=self.device
        )
        
        # Simplified advantage calculation
        # In practice, would use value function estimates
        advantages = rewards - rewards.mean()
        advantages = advantages / (advantages.std() + 1e-8)
        
        return advantages
    
    def _ppo_update(self,
                    experiences: List[Dict],
                    advantages: torch.Tensor) -> tuple:
        """
        Perform PPO update.
        
        Args:
            experiences: Experience batch
            advantages: Computed advantages
            
        Returns:
            (policy_loss, value_loss, kl_div)
        """
        self.policy.train()
        
        total_policy_loss = 0.0
        total_value_loss = 0.0
        total_kl = 0.0
        
        for epoch in range(self.config.ppo_epochs):
            # Compute policy ratio (simplified)
            # In practice, would compute log prob ratios
            
            # Clipped surrogate objective
            ratio = torch.ones_like(advantages)  # Simplified
            clipped_ratio = torch.clamp(
                ratio,
                1 - self.config.clip_range,
                1 + self.config.clip_range
            )
            
            # Policy loss
            policy_loss = -torch.min(
                ratio * advantages,
                clipped_ratio * advantages
            ).mean()
            
            # Value loss (simplified)
            value_loss = torch.tensor(0.0, device=self.device)
            
            # Total loss
            loss = policy_loss + 0.5 * value_loss
            
            # Backward pass
            self.optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.policy.parameters(), 1.0)
            self.optimizer.step()
            
            total_policy_loss += policy_loss.item()
            total_value_loss += value_loss.item()
            total_kl += 0.0  # Would compute actual KL
        
        avg_policy_loss = total_policy_loss / self.config.ppo_epochs
        avg_value_loss = total_value_loss / self.config.ppo_epochs
        avg_kl = total_kl / self.config.ppo_epochs
        
        return avg_policy_loss, avg_value_loss, avg_kl
    
    def save_checkpoint(self, path: str):
        """Save trained policy"""
        torch.save({
            'policy_state_dict': self.policy.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'config': self.config
        }, path)
        print(f"✓ RLHF checkpoint saved: {path}")
    
    def load_checkpoint(self, path: str):
        """Load trained policy"""
        checkpoint = torch.load(path)
        self.policy.load_state_dict(checkpoint['policy_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        print(f"✓ RLHF checkpoint loaded: {path}")


def create_comparison_dataset(base_data: List[Dict],
                              preference_function: Callable) -> List[Dict]:
    """
    Create comparison dataset for reward model training.
    
    Args:
        base_data: Base dataset with inputs
        preference_function: Function to determine preferences
        
    Returns:
        Comparison dataset
    """
    comparison_data = []
    
    for item in base_data:
        # Generate multiple outputs
        outputs = [
            f"Output A: {item['text']}",
            f"Output B: {item['text']}"
        ]
        
        # Get preferences
        scores = [preference_function(item['text'], out) for out in outputs]
        
        preferred_idx = np.argmax(scores)
        rejected_idx = 1 - preferred_idx
        
        comparison_data.append({
            'input': item['text'],
            'preferred': outputs[preferred_idx],
            'rejected': outputs[rejected_idx]
        })
    
    return comparison_data
