#!/usr/bin/env python3
"""
🧹 RESOURCE CLEANUP UTILITY
Kills hanging Python processes and clears GPU memory before training
"""

import subprocess
import sys
import psutil
import torch
import time

def kill_hanging_python_processes():
    """Kill any hanging Python processes that might be holding resources"""
    killed_count = 0
    current_pid = psutil.Process().pid
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if (proc.info['name'] == 'python.exe' and 
                proc.info['pid'] != current_pid and
                proc.info['cmdline'] and
                any('auto_s_tier_trainer' in arg for arg in proc.info['cmdline'])):
                
                print(f"🔴 Killing hanging training process: PID {proc.info['pid']}")
                proc.kill()
                killed_count += 1
                time.sleep(0.5)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return killed_count

def clear_gpu_memory():
    """Clear GPU memory cache"""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        print(f"🧹 Cleared GPU cache")
        return True
    return False

def main():
    print("🧹 CLEANING UP RESOURCES...")
    
    killed = kill_hanging_python_processes()
    gpu_cleared = clear_gpu_memory()
    
    print(f"✅ Cleanup complete: {killed} processes killed, GPU cache cleared: {gpu_cleared}")

if __name__ == "__main__":
    main()