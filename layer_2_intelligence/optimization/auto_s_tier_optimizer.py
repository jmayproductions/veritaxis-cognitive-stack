#!/usr/bin/env python3
"""
🎯 AUTO S-TIER OPTIMIZER
Self-optimizing module that automatically adjusts LR and augmentation
when approaching S-tier to ensure final convergence without babysitting.
"""

import torch
import logging

logger = logging.getLogger(__name__)

class AutoSTierOptimizer:
    """
    Auto S-tier optimizer that intelligently adjusts training parameters
    when approaching S-tier performance for final convergence polish.
    """
    
    def __init__(self, optimizer, scheduler, dataset=None,
                 loss_threshold=0.08, min_lr=1e-7, anneal_factor=0.5, 
                 early_polish_threshold=0.01, early_polish_patience=2):
        """
        Args:
            optimizer: torch optimizer
            scheduler: learning rate scheduler (can be None)
            dataset: dataset object with augmentation pipeline (must support enable_augmentation)
            loss_threshold: loss value at which to start fine-tuning (default: 0.08)
            min_lr: minimum learning rate to anneal toward (default: 1e-7)
            anneal_factor: factor to reduce LR each time threshold crossed (default: 0.5)
            early_polish_threshold: improvement threshold for early polish mode (default: 0.01)
            early_polish_patience: epochs to wait before early polish (default: 2)
        """
        self.optimizer = optimizer
        self.scheduler = scheduler
        self.dataset = dataset
        self.loss_threshold = loss_threshold
        self.min_lr = min_lr
        self.anneal_factor = anneal_factor
        self.early_polish_threshold = early_polish_threshold
        self.early_polish_patience = early_polish_patience
        
        # State tracking
        self.annealed = False
        self.augmentation_disabled = False
        self.original_lr = optimizer.param_groups[0]['lr']
        self.last_loss = float('inf')
        self.improvement_count = 0
        
        logger.info(f"🎯 AUTO S-TIER OPTIMIZER INITIALIZED:")
        logger.info(f"   📉 LR Anneal Threshold: {loss_threshold}")
        logger.info(f"   🔻 Min LR Floor: {min_lr:.1e}")
        logger.info(f"   📐 Anneal Factor: {anneal_factor}")
        logger.info(f"   🛑 Early Polish: < {early_polish_threshold} improvement for {early_polish_patience} epochs")

    def step(self, current_loss, epoch, total_epochs):
        """
        Step the auto-optimizer based on current training state.
        Call this after each epoch with the current loss.
        """
        current_lr = self.optimizer.param_groups[0]['lr']
        
        # Calculate improvement
        improvement = (self.last_loss - current_loss) / max(self.last_loss, 1e-10)
        
        # 🎯 LR Auto-Anneal when approaching S-tier
        if current_loss <= self.loss_threshold and not self.annealed:
            new_lr = max(current_lr * self.anneal_factor, self.min_lr)
            for param_group in self.optimizer.param_groups:
                param_group['lr'] = new_lr
            self.annealed = True
            logger.info(f"🎯 APPROACHING S-TIER: Loss {current_loss:.6f} < {self.loss_threshold}")
            logger.info(f"🔻 ANNEALING LR: {current_lr:.2e} → {new_lr:.2e}")
            
            # Recreate scheduler with new LR if it's SGDR
            if self.scheduler and hasattr(self.scheduler, 'T_0'):
                from torch.optim.lr_scheduler import CosineAnnealingWarmRestarts
                self.scheduler = CosineAnnealingWarmRestarts(
                    self.optimizer,
                    T_0=self.scheduler.T_0,
                    T_mult=getattr(self.scheduler, 'T_mult', 1),
                    eta_min=self.min_lr
                )
                logger.info(f"🔄 SGDR SCHEDULER RESET: eta_min → {self.min_lr:.1e}")

        # 🛑 Dynamic early polish: disable augmentation when improvement stalls
        if improvement < self.early_polish_threshold:
            self.improvement_count += 1
        else:
            self.improvement_count = 0
            
        if (self.improvement_count >= self.early_polish_patience or 
            epoch >= int(total_epochs * 0.8)) and not self.augmentation_disabled:
            if self.dataset and hasattr(self.dataset, 'enable_augmentation'):
                self.dataset.enable_augmentation = False
                reason = "improvement stalled" if self.improvement_count >= self.early_polish_patience else "final 20%"
                logger.info(f"🛑 FINAL POLISH MODE: Augmentation disabled ({reason}) at epoch {epoch+1}/{total_epochs}")
                logger.info(f"🎨 CLEAN TRAINING: Using raw frames for precise convergence")
            self.augmentation_disabled = True

        # Step scheduler normally if present
        if self.scheduler:
            if hasattr(self.scheduler, 'step'):
                # Handle ReduceLROnPlateau differently
                if hasattr(self.scheduler, 'mode'):
                    self.scheduler.step(current_loss)
                else:
                    self.scheduler.step()
        
        # Update tracking
        self.last_loss = current_loss

    def get_status(self):
        """Get current optimizer status for logging"""
        return {
            "annealed": self.annealed,
            "augmentation_disabled": self.augmentation_disabled,
            "current_lr": self.optimizer.param_groups[0]['lr'],
            "loss_threshold": self.loss_threshold,
            "min_lr": self.min_lr
        }