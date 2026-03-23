#!/usr/bin/env python3
"""
Production Deployment Manager - Complete Production System for A-grade LoRA Models

This script provides a complete production deployment system with automated
setup, monitoring, scaling, and maintenance for enterprise-grade LoRA models.
"""

import os
import sys
import json
import time
import subprocess
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

class ProductionDeploymentManager:
    """Complete production deployment and management system"""
    
    def __init__(self, config_file: str = "production_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.project_root = Path.cwd()
        
    def load_config(self) -> Dict:
        """Load production configuration"""
        default_config = {
            "deployment": {
                "environment": "production",
                "gpu_enabled": True,
                "replicas": 1,
                "auto_scale": True,
                "max_replicas": 3
            },
            "monitoring": {
                "enabled": True,
                "prometheus": True,
                "grafana": True,
                "log_level": "INFO"
            },
            "security": {
                "ssl_enabled": False,
                "rate_limiting": True,
                "auth_required": True
            },
            "models": {
                "auto_discover": True,
                "validation_on_startup": True,
                "backup_enabled": True
            }
        }
        
        if Path(self.config_file).exists():
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict):
                        for subkey, subvalue in value.items():
                            if subkey not in config[key]:
                                config[key][subkey] = subvalue
                return config
        else:
            # Create default config
            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
    
    def pre_deployment_check(self) -> bool:
        """Comprehensive pre-deployment validation"""
        print("🔍 PRE-DEPLOYMENT VALIDATION")
        print("=" * 50)
        
        checks = {
            "Python Environment": self._check_python_environment(),
            "Required Files": self._check_required_files(),
            "A-grade Models": self._check_a_grade_models(),
            "Dependencies": self._check_dependencies(),
            "Docker Setup": self._check_docker_setup(),
            "GPU Availability": self._check_gpu_availability(),
            "Port Availability": self._check_port_availability(),
            "System Resources": self._check_system_resources()
        }
        
        for check_name, result in checks.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{check_name:20} {status}")
        
        all_passed = all(checks.values())
        
        if all_passed:
            print("\n🎉 All pre-deployment checks passed!")
            return True
        else:
            print("\n⚠️  Some checks failed. Please resolve issues before deployment.")
            return False
    
    def _check_python_environment(self) -> bool:
        """Check Python version and basic imports"""
        try:
            version = sys.version_info
            if version.major != 3 or version.minor < 8:
                return False
            
            # Test critical imports
            import torch
            import fastapi
            import uvicorn
            return True
        except ImportError:
            return False
    
    def _check_required_files(self) -> bool:
        """Check if all required files exist"""
        required_files = [
            "production_model_system.py",
            "production_api_service.py", 
            "ultra_sensitive_trainer.py",
            "Dockerfile",
            "docker-compose.production.yml"
        ]
        
        return all(Path(f).exists() for f in required_files)
    
    def _check_a_grade_models(self) -> bool:
        """Check for available A-grade models"""
        model_paths = [
            "complete_lora_output/100_Seaside_Environment/100_Seaside_Environment_ultra_lora.pth",
            "ultra_sensitive_lora_best.pth"
        ]
        
        return any(Path(p).exists() for p in model_paths)
    
    def _check_dependencies(self) -> bool:
        """Check if required dependencies are installed"""
        try:
            result = subprocess.run([
                sys.executable, "-c", 
                "import torch, fastapi, uvicorn, numpy, psutil"
            ], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def _check_docker_setup(self) -> bool:
        """Check Docker availability"""
        try:
            result = subprocess.run(["docker", "--version"], capture_output=True)
            if result.returncode != 0:
                return False
            
            # Check docker-compose
            result = subprocess.run(["docker-compose", "--version"], capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def _check_gpu_availability(self) -> bool:
        """Check GPU availability if enabled"""
        if not self.config["deployment"]["gpu_enabled"]:
            return True  # GPU not required
        
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
    
    def _check_port_availability(self) -> bool:
        """Check if required ports are available"""
        import socket
        
        ports_to_check = [8000, 3000, 9090]  # API, Grafana, Prometheus
        
        for port in ports_to_check:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                if s.connect_ex(('localhost', port)) == 0:
                    return False  # Port is in use
        
        return True
    
    def _check_system_resources(self) -> bool:
        """Check system resources"""
        try:
            import psutil
            
            # Check memory (minimum 4GB)
            memory_gb = psutil.virtual_memory().total / (1024**3)
            if memory_gb < 4:
                return False
            
            # Check disk space (minimum 10GB free)
            disk_free_gb = psutil.disk_usage('.').free / (1024**3)
            if disk_free_gb < 10:
                return False
            
            return True
        except:
            return False
    
    def deploy_production(self):
        """Deploy the complete production system"""
        print("🚀 PRODUCTION DEPLOYMENT")
        print("=" * 50)
        
        # Pre-deployment checks
        if not self.pre_deployment_check():
            print("❌ Pre-deployment checks failed. Aborting deployment.")
            return False
        
        print("\n📦 Building production containers...")
        self._build_containers()
        
        print("\n🔄 Starting production services...")
        self._start_services()
        
        print("\n🏥 Performing health checks...")
        if self._health_check_services():
            print("\n✅ Production deployment successful!")
            self._print_deployment_info()
            return True
        else:
            print("\n❌ Health checks failed. Checking logs...")
            self._show_logs()
            return False
    
    def _build_containers(self):
        """Build Docker containers"""
        try:
            subprocess.run([
                "docker-compose", "-f", "docker-compose.production.yml", "build"
            ], check=True)
            print("✅ Containers built successfully")
        except subprocess.CalledProcessError:
            print("❌ Container build failed")
            raise
    
    def _start_services(self):
        """Start all production services"""
        try:
            subprocess.run([
                "docker-compose", "-f", "docker-compose.production.yml", "up", "-d"
            ], check=True)
            print("✅ Services started successfully")
            
            # Wait for services to initialize
            print("⏳ Waiting for services to initialize...")
            time.sleep(30)
            
        except subprocess.CalledProcessError:
            print("❌ Service startup failed")
            raise
    
    def _health_check_services(self) -> bool:
        """Check health of all services"""
        import requests
        import time
        
        services = {
            "LoRA API": "http://localhost:8000/health",
            "Prometheus": "http://localhost:9090/-/healthy",
            "Grafana": "http://localhost:3000/api/health"
        }
        
        for service_name, health_url in services.items():
            print(f"🔍 Checking {service_name}...")
            
            for attempt in range(5):  # 5 attempts
                try:
                    response = requests.get(health_url, timeout=10)
                    if response.status_code == 200:
                        print(f"✅ {service_name} healthy")
                        break
                    else:
                        print(f"⚠️  {service_name} returned {response.status_code}")
                except Exception as e:
                    if attempt < 4:  # Not the last attempt
                        print(f"🔄 Retrying {service_name} in 10 seconds...")
                        time.sleep(10)
                    else:
                        print(f"❌ {service_name} health check failed: {str(e)}")
                        return False
        
        return True
    
    def _show_logs(self):
        """Show service logs for debugging"""
        try:
            subprocess.run([
                "docker-compose", "-f", "docker-compose.production.yml", "logs", "--tail=50"
            ])
        except subprocess.CalledProcessError:
            print("Could not retrieve logs")
    
    def _print_deployment_info(self):
        """Print deployment information"""
        print("\n🌟 PRODUCTION SYSTEM DEPLOYED SUCCESSFULLY!")
        print("=" * 60)
        print("🔗 Service URLs:")
        print("   • API Documentation: http://localhost:8000/docs")
        print("   • Health Check:      http://localhost:8000/health")
        print("   • Prometheus:        http://localhost:9090")
        print("   • Grafana:          http://localhost:3000")
        print("\n🔐 Authentication:")
        print("   • API Token: Use 'prod_' prefix (e.g., 'prod_your_token')")
        print("   • Grafana: admin / admin123")
        print("\n📊 Monitoring:")
        print("   • Model metrics available in Grafana")
        print("   • Logs: docker-compose logs -f")
        print("\n🚀 Ready for A-grade LoRA inference!")
    
    def stop_production(self):
        """Stop all production services"""
        print("🛑 STOPPING PRODUCTION SERVICES")
        print("=" * 40)
        
        try:
            subprocess.run([
                "docker-compose", "-f", "docker-compose.production.yml", "down"
            ], check=True)
            print("✅ Production services stopped")
        except subprocess.CalledProcessError:
            print("❌ Failed to stop services")
    
    def update_deployment(self):
        """Update existing deployment"""
        print("🔄 UPDATING PRODUCTION DEPLOYMENT")
        print("=" * 40)
        
        # Rebuild and restart
        self._build_containers()
        
        subprocess.run([
            "docker-compose", "-f", "docker-compose.production.yml", "up", "-d", "--force-recreate"
        ])
        
        print("✅ Deployment updated")
    
    def backup_models(self):
        """Backup production models"""
        print("💾 BACKING UP PRODUCTION MODELS")
        print("=" * 40)
        
        backup_dir = f"model_backups/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        
        # Copy model registry
        import shutil
        if Path("production_model_registry").exists():
            shutil.copytree("production_model_registry", f"{backup_dir}/registry")
        
        # Copy model files
        if Path("complete_lora_output").exists():
            shutil.copytree("complete_lora_output", f"{backup_dir}/models")
        
        print(f"✅ Models backed up to {backup_dir}")

def main():
    parser = argparse.ArgumentParser(description="Production Deployment Manager")
    parser.add_argument("action", choices=[
        "check", "deploy", "stop", "update", "backup", "status"
    ], help="Action to perform")
    
    args = parser.parse_args()
    
    manager = ProductionDeploymentManager()
    
    if args.action == "check":
        success = manager.pre_deployment_check()
        exit(0 if success else 1)
    elif args.action == "deploy":
        success = manager.deploy_production()
        exit(0 if success else 1)
    elif args.action == "stop":
        manager.stop_production()
    elif args.action == "update":
        manager.update_deployment()
    elif args.action == "backup":
        manager.backup_models()
    elif args.action == "status":
        # Show service status
        subprocess.run([
            "docker-compose", "-f", "docker-compose.production.yml", "ps"
        ])

if __name__ == "__main__":
    main()