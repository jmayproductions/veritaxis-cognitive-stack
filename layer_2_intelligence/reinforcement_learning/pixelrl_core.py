"""
PixelRL Core Architecture
Multi-Agent Reinforcement Learning for Pixel-wise Image Processing

Based on: "PixelRL: Fully Convolutional Network with Reinforcement Learning for Image Processing"
Paper: https://arxiv.org/abs/1811.04323

Implementation includes:
- Multi-agent system where each pixel has an independent agent
- FCN-based actor-critic architecture
- Pixel-wise reward computation
- Reward map convolution for spatial context
- Distributed pixel learning coordination
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.distributions import Categorical
from typing import Dict, List, Tuple, Optional, Union
import numpy as np
import math


class DilatedConvBlock(nn.Module):
    """
    Dilated convolution block with residual connections.
    Used for expanding receptive field without losing resolution.
    """
    
    def __init__(self, in_channels: int, out_channels: int, 
                 dilation: int = 1, use_residual: bool = True):
        super().__init__()
        self.use_residual = use_residual and (in_channels == out_channels)
        
        self.conv = nn.Conv2d(
            in_channels, out_channels, 
            kernel_size=3, padding=dilation, 
            dilation=dilation, bias=True
        )
        self.bn = nn.BatchNorm2d(out_channels)
        self.activation = nn.ReLU(inplace=True)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass through dilated conv block."""
        residual = x if self.use_residual else None
        
        out = self.conv(x)
        out = self.bn(out)
        out = self.activation(out)
        
        if residual is not None:
            out = out + residual
            
        return out


class PixelActor(nn.Module):
    """
    Pixel-wise actor network for policy learning.
    Each pixel independently chooses actions based on local and global context.
    """
    
    def __init__(self, in_channels: int = 1, n_actions: int = 9, 
                 base_channels: int = 64):
        super().__init__()
        self.n_actions = n_actions
        
        # Initial feature extraction
        self.conv1 = nn.Conv2d(in_channels, base_channels, 3, padding=1, bias=True)
        
        # Dilated convolution layers for multi-scale context
        self.diconv2 = DilatedConvBlock(base_channels, base_channels, dilation=2)
        self.diconv3 = DilatedConvBlock(base_channels, base_channels, dilation=3)
        self.diconv4 = DilatedConvBlock(base_channels, base_channels, dilation=4)
        
        # Policy-specific layers
        self.diconv5_pi = DilatedConvBlock(base_channels, base_channels, dilation=3)
        self.diconv6_pi = DilatedConvBlock(base_channels, base_channels, dilation=2)
        
        # Final policy output
        self.policy_head = nn.Conv2d(base_channels, n_actions, 3, padding=1, bias=True)
        
        # Initialize weights
        self._initialize_weights()
        
    def _initialize_weights(self):
        """Initialize network weights."""
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through actor network.
        
        Args:
            x: [B, C, H, W] - input image/features
            
        Returns:
            policy_logits: [B, n_actions, H, W] - action logits for each pixel
        """
        # Feature extraction
        h = F.relu(self.conv1(x))
        
        # Multi-scale dilated convolutions
        h = self.diconv2(h)
        h = self.diconv3(h)
        h = self.diconv4(h)
        
        # Policy-specific processing
        h_pi = self.diconv5_pi(h)
        h_pi = self.diconv6_pi(h_pi)
        
        # Output policy logits
        policy_logits = self.policy_head(h_pi)
        
        return policy_logits


class PixelCritic(nn.Module):
    """
    Pixel-wise critic network for value function estimation.
    Estimates value for each pixel position.
    """
    
    def __init__(self, in_channels: int = 1, base_channels: int = 64):
        super().__init__()
        
        # Shared feature extraction (same as actor)
        self.conv1 = nn.Conv2d(in_channels, base_channels, 3, padding=1, bias=True)
        self.diconv2 = DilatedConvBlock(base_channels, base_channels, dilation=2)
        self.diconv3 = DilatedConvBlock(base_channels, base_channels, dilation=3)
        self.diconv4 = DilatedConvBlock(base_channels, base_channels, dilation=4)
        
        # Value-specific layers
        self.diconv5_v = DilatedConvBlock(base_channels, base_channels, dilation=3)
        self.diconv6_v = DilatedConvBlock(base_channels, base_channels, dilation=2)
        
        # Final value output
        self.value_head = nn.Conv2d(base_channels, 1, 3, padding=1, bias=True)
        
        # Initialize weights
        self._initialize_weights()
        
    def _initialize_weights(self):
        """Initialize network weights."""
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through critic network.
        
        Args:
            x: [B, C, H, W] - input image/features
            
        Returns:
            values: [B, 1, H, W] - value estimates for each pixel
        """
        # Feature extraction
        h = F.relu(self.conv1(x))
        
        # Multi-scale dilated convolutions
        h = self.diconv2(h)
        h = self.diconv3(h)
        h = self.diconv4(h)
        
        # Value-specific processing
        h_v = self.diconv5_v(h)
        h_v = self.diconv6_v(h_v)
        
        # Output value estimates
        values = self.value_head(h_v)
        
        return values


class PixelActorCritic(nn.Module):
    """
    Combined actor-critic network for PixelRL.
    Shares feature extraction between policy and value networks.
    """
    
    def __init__(self, in_channels: int = 1, n_actions: int = 9, 
                 base_channels: int = 64, shared_layers: bool = True):
        super().__init__()
        self.n_actions = n_actions
        self.shared_layers = shared_layers
        
        if shared_layers:
            # Shared feature extraction
            self.conv1 = nn.Conv2d(in_channels, base_channels, 3, padding=1, bias=True)
            self.diconv2 = DilatedConvBlock(base_channels, base_channels, dilation=2)
            self.diconv3 = DilatedConvBlock(base_channels, base_channels, dilation=3)
            self.diconv4 = DilatedConvBlock(base_channels, base_channels, dilation=4)
            
            # Separate heads for policy and value
            self.actor_head = nn.Sequential(
                DilatedConvBlock(base_channels, base_channels, dilation=3),
                DilatedConvBlock(base_channels, base_channels, dilation=2),
                nn.Conv2d(base_channels, n_actions, 3, padding=1, bias=True)
            )
            
            self.critic_head = nn.Sequential(
                DilatedConvBlock(base_channels, base_channels, dilation=3),
                DilatedConvBlock(base_channels, base_channels, dilation=2),
                nn.Conv2d(base_channels, 1, 3, padding=1, bias=True)
            )
        else:
            # Separate actor and critic networks
            self.actor = PixelActor(in_channels, n_actions, base_channels)
            self.critic = PixelCritic(in_channels, base_channels)
        
        # Initialize weights
        self._initialize_weights()
    
    def _initialize_weights(self):
        """Initialize network weights."""
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through actor-critic network.
        
        Args:
            x: [B, C, H, W] - input image/features
            
        Returns:
            Tuple of (policy_logits, values)
            - policy_logits: [B, n_actions, H, W] - action logits for each pixel
            - values: [B, 1, H, W] - value estimates for each pixel
        """
        if self.shared_layers:
            # Shared feature extraction
            h = F.relu(self.conv1(x))
            h = self.diconv2(h)
            h = self.diconv3(h)
            h = self.diconv4(h)
            
            # Separate heads
            policy_logits = self.actor_head(h)
            values = self.critic_head(h)
        else:
            # Separate networks
            policy_logits = self.actor(x)
            values = self.critic(x)
        
        return policy_logits, values


class RewardMapConvolution(nn.Module):
    """
    Reward map convolution for spatial context in pixel rewards.
    Spreads reward information to neighboring pixels.
    """
    
    def __init__(self, kernel_size: int = 3, sigma: float = 1.0):
        super().__init__()
        self.kernel_size = kernel_size
        self.sigma = sigma
        
        # Create Gaussian kernel for reward spreading
        self.register_buffer('gaussian_kernel', self._create_gaussian_kernel())
        
    def _create_gaussian_kernel(self) -> torch.Tensor:
        """Create Gaussian convolution kernel."""
        kernel_size = self.kernel_size
        sigma = self.sigma
        
        # Create coordinate grids
        coords = torch.arange(kernel_size, dtype=torch.float32)
        coords = coords - (kernel_size - 1) / 2
        
        # Create 2D Gaussian
        x_grid, y_grid = torch.meshgrid(coords, coords, indexing='ij')
        gaussian = torch.exp(-(x_grid**2 + y_grid**2) / (2 * sigma**2))
        gaussian = gaussian / gaussian.sum()
        
        # Reshape for convolution
        gaussian = gaussian.unsqueeze(0).unsqueeze(0)  # [1, 1, K, K]
        
        return gaussian
    
    def forward(self, reward_map: torch.Tensor) -> torch.Tensor:
        """
        Apply reward map convolution.
        
        Args:
            reward_map: [B, 1, H, W] - pixel-wise rewards
            
        Returns:
            smoothed_rewards: [B, 1, H, W] - spatially smoothed rewards
        """
        # Apply Gaussian convolution
        padding = self.kernel_size // 2
        smoothed_rewards = F.conv2d(
            reward_map, 
            self.gaussian_kernel, 
            padding=padding
        )
        
        return smoothed_rewards


class PixelEnvironment(nn.Module):
    """
    Base environment for pixel-wise reinforcement learning.
    Defines the state space, action space, and reward functions.
    """
    
    def __init__(self, n_actions: int = 9, action_space: str = 'discrete'):
        super().__init__()
        self.n_actions = n_actions
        self.action_space = action_space
        
        # Define action mappings for image processing
        if action_space == 'discrete':
            # 9 discrete actions: 8 directions + no-op
            self.action_deltas = torch.tensor([
                [0, 0],    # no-op
                [-1, -1],  # up-left
                [-1, 0],   # up
                [-1, 1],   # up-right
                [0, -1],   # left
                [0, 1],    # right
                [1, -1],   # down-left
                [1, 0],    # down
                [1, 1]     # down-right
            ], dtype=torch.float32)
        
        # Reward map convolution
        self.reward_conv = RewardMapConvolution()
        
    def reset(self, batch_size: int, height: int, width: int) -> Dict[str, torch.Tensor]:
        """
        Reset environment to initial state.
        
        Args:
            batch_size: Number of parallel environments
            height: Image height
            width: Image width
            
        Returns:
            Initial state dictionary
        """
        raise NotImplementedError("Subclasses must implement reset method")
    
    def step(self, state: Dict[str, torch.Tensor], 
             actions: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Take environment step with pixel actions.
        
        Args:
            state: Current state dictionary
            actions: [B, H, W] - action indices for each pixel
            
        Returns:
            New state dictionary with rewards and done flags
        """
        raise NotImplementedError("Subclasses must implement step method")
    
    def compute_reward(self, state: Dict[str, torch.Tensor], 
                      actions: torch.Tensor, 
                      next_state: Dict[str, torch.Tensor]) -> torch.Tensor:
        """
        Compute pixel-wise rewards.
        
        Args:
            state: Current state
            actions: Taken actions
            next_state: Resulting state
            
        Returns:
            rewards: [B, 1, H, W] - pixel-wise rewards
        """
        raise NotImplementedError("Subclasses must implement compute_reward method")
    
    def apply_reward_convolution(self, rewards: torch.Tensor) -> torch.Tensor:
        """Apply reward map convolution for spatial context."""
        return self.reward_conv(rewards)


class MultiAgentCoordinator(nn.Module):
    """
    Coordinates multiple pixel agents for distributed learning.
    Handles communication and synchronization between pixel agents.
    """
    
    def __init__(self, n_agents: int, hidden_dim: int = 64):
        super().__init__()
        self.n_agents = n_agents
        self.hidden_dim = hidden_dim
        
        # Global state aggregation
        self.global_aggregator = nn.Sequential(
            nn.Conv2d(hidden_dim, hidden_dim, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(hidden_dim, hidden_dim, 3, padding=1),
            nn.ReLU(inplace=True)
        )
        
        # Communication channels
        self.communication_net = nn.Sequential(
            nn.Conv2d(hidden_dim * 2, hidden_dim, 1),
            nn.ReLU(inplace=True),
            nn.Conv2d(hidden_dim, hidden_dim, 1)
        )
        
    def forward(self, local_features: torch.Tensor) -> torch.Tensor:
        """
        Coordinate between pixel agents.
        
        Args:
            local_features: [B, C, H, W] - local pixel features
            
        Returns:
            coordinated_features: [B, C, H, W] - features with coordination
        """
        # Global context aggregation
        global_context = self.global_aggregator(local_features)
        
        # Combine local and global information
        combined = torch.cat([local_features, global_context], dim=1)
        coordination_signal = self.communication_net(combined)
        
        # Add coordination signal to local features
        coordinated_features = local_features + coordination_signal
        
        return coordinated_features


class PixelRLModel(nn.Module):
    """
    Complete PixelRL model combining all components.
    Multi-agent reinforcement learning for pixel-wise image processing.
    """
    
    def __init__(self, 
                 in_channels: int = 1,
                 n_actions: int = 9,
                 base_channels: int = 64,
                 use_coordination: bool = True,
                 use_reward_conv: bool = True):
        super().__init__()
        
        self.n_actions = n_actions
        self.use_coordination = use_coordination
        self.use_reward_conv = use_reward_conv
        
        # Core actor-critic network
        self.actor_critic = PixelActorCritic(
            in_channels=in_channels,
            n_actions=n_actions,
            base_channels=base_channels,
            shared_layers=True
        )
        
        # Multi-agent coordination
        if use_coordination:
            self.coordinator = MultiAgentCoordinator(
                n_agents=n_actions,
                hidden_dim=base_channels
            )
        
        # Reward map convolution
        if use_reward_conv:
            self.reward_conv = RewardMapConvolution()
    
    def forward(self, state: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Forward pass through PixelRL model.
        
        Args:
            state: [B, C, H, W] - input state (image)
            
        Returns:
            Dictionary containing policy logits and values
        """
        # Get policy and value outputs
        policy_logits, values = self.actor_critic(state)
        
        # Apply coordination if enabled
        if self.use_coordination:
            # Extract features for coordination (use intermediate features)
            with torch.no_grad():
                h = F.relu(self.actor_critic.conv1(state))
                h = self.actor_critic.diconv2(h)
                coordinated_h = self.coordinator(h)
            
            # Recompute outputs with coordination
            h = self.actor_critic.diconv3(coordinated_h)
            h = self.actor_critic.diconv4(h)
            policy_logits = self.actor_critic.actor_head(h)
            values = self.actor_critic.critic_head(h)
        
        # Convert logits to probabilities
        policy_probs = F.softmax(policy_logits, dim=1)
        
        return {
            'policy_logits': policy_logits,
            'policy_probs': policy_probs,
            'values': values
        }
    
    def sample_actions(self, policy_logits: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Sample actions from policy logits.
        
        Args:
            policy_logits: [B, n_actions, H, W] - policy logits
            
        Returns:
            Dictionary containing actions and log probabilities
        """
        B, n_actions, H, W = policy_logits.shape
        
        # Reshape for categorical sampling
        logits_flat = policy_logits.permute(0, 2, 3, 1).reshape(-1, n_actions)
        
        # Create categorical distribution
        dist = Categorical(logits=logits_flat)
        
        # Sample actions
        actions_flat = dist.sample()
        log_probs_flat = dist.log_prob(actions_flat)
        
        # Reshape back to spatial dimensions
        actions = actions_flat.reshape(B, H, W)
        log_probs = log_probs_flat.reshape(B, 1, H, W)
        
        return {
            'actions': actions,
            'log_probs': log_probs,
            'entropy': dist.entropy().reshape(B, 1, H, W)
        }
    
    def compute_advantages(self, rewards: torch.Tensor, 
                          values: torch.Tensor,
                          next_values: torch.Tensor,
                          dones: torch.Tensor,
                          gamma: float = 0.99) -> torch.Tensor:
        """
        Compute advantages for policy gradient.
        
        Args:
            rewards: [B, 1, H, W] - pixel-wise rewards
            values: [B, 1, H, W] - current value estimates
            next_values: [B, 1, H, W] - next value estimates
            dones: [B, 1, H, W] - done flags
            gamma: Discount factor
            
        Returns:
            advantages: [B, 1, H, W] - computed advantages
        """
        # Apply reward convolution if enabled
        if self.use_reward_conv:
            rewards = self.reward_conv(rewards)
        
        # Compute TD targets
        td_targets = rewards + gamma * next_values * (1 - dones.float())
        
        # Compute advantages
        advantages = td_targets - values
        
        return advantages


def create_pixelrl_model(config: Dict) -> PixelRLModel:
    """
    Factory function to create PixelRL model from configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        PixelRL model instance
    """
    return PixelRLModel(
        in_channels=config.get('in_channels', 1),
        n_actions=config.get('n_actions', 9),
        base_channels=config.get('base_channels', 64),
        use_coordination=config.get('use_coordination', True),
        use_reward_conv=config.get('use_reward_conv', True)
    )


# Example usage and testing
if __name__ == "__main__":
    # Test PixelRL model components
    print("Testing PixelRL Model Components:")
    
    # Create model
    model = PixelRLModel()
    
    # Test input
    batch_size = 2
    height, width = 64, 64
    state = torch.randn(batch_size, 1, height, width)
    
    # Forward pass
    with torch.no_grad():
        outputs = model(state)
    
    print(f"Policy logits shape: {outputs['policy_logits'].shape}")
    print(f"Policy probs shape: {outputs['policy_probs'].shape}")
    print(f"Values shape: {outputs['values'].shape}")
    
    # Test action sampling
    action_outputs = model.sample_actions(outputs['policy_logits'])
    print(f"Actions shape: {action_outputs['actions'].shape}")
    print(f"Log probs shape: {action_outputs['log_probs'].shape}")
    print(f"Entropy shape: {action_outputs['entropy'].shape}")
    
    # Test individual components
    print("\nComponent Tests:")
    
    # Test actor
    actor = PixelActor(in_channels=1, n_actions=9)
    policy_logits = actor(state)
    print(f"Actor output shape: {policy_logits.shape}")
    
    # Test critic
    critic = PixelCritic(in_channels=1)
    values = critic(state)
    print(f"Critic output shape: {values.shape}")
    
    # Test reward convolution
    reward_conv = RewardMapConvolution()
    rewards = torch.randn(batch_size, 1, height, width)
    smoothed_rewards = reward_conv(rewards)
    print(f"Reward convolution output shape: {smoothed_rewards.shape}")
    
    print("\nPixelRL core system tests completed successfully!")