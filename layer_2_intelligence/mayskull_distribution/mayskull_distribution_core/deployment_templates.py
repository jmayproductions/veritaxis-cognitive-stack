"""
MaySkull Deployment Templates v1.0.0

Template generation for Kubernetes, Docker, Terraform, Ansible deployments.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4
from dataclasses import dataclass

from .schemas import (
    DistroType, DeploymentTarget, DeploymentTemplate,
    PackageFormat, ComponentCategory
)


@dataclass
class GeneratedTemplate:
    """Generated deployment template"""
    template_id: UUID
    name: str
    target: DeploymentTarget
    format: str
    content: str
    created_at: datetime
    metadata: Dict[str, Any]


class DeploymentTemplateGenerator:
    """
    MaySkull Deployment Template Generator
    
    Generates deployment templates for:
    - Kubernetes (YAML manifests, Helm charts)
    - Docker (Compose, Dockerfile)
    - Terraform (AWS, Azure, GCP)
    - Ansible (playbooks, roles)
    """
    
    def __init__(self, output_dir: str = "./templates"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_templates: Dict[UUID, GeneratedTemplate] = {}
    
    def generate_kubernetes_deployment(
        self,
        name: str,
        version: str,
        replicas: int = 3,
        resources: Optional[Dict[str, Any]] = None,
        env_vars: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedTemplate:
        """Generate Kubernetes deployment manifest"""
        resources = resources or {
            "requests": {"memory": "2Gi", "cpu": "1"},
            "limits": {"memory": "8Gi", "cpu": "4"}
        }
        
        content = f'''apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}
  labels:
    app: mayskull
    component: {name}
    version: "{version}"
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: mayskull
      component: {name}
  template:
    metadata:
      labels:
        app: mayskull
        component: {name}
        version: "{version}"
    spec:
      containers:
      - name: {name}
        image: mayskull/{name}:{version}
        ports:
        - containerPort: 8000
          name: http
        - containerPort: 50051
          name: grpc
        resources:
          requests:
            memory: "{resources['requests']['memory']}"
            cpu: "{resources['requests']['cpu']}"
          limits:
            memory: "{resources['limits']['memory']}"
            cpu: "{resources['limits']['cpu']}"
        env:
        - name: MAYSKULL_VERSION
          value: "{version}"
        - name: MAYSKULL_COMPONENT
          value: "{name}"
'''
        
        if env_vars:
            for key, value in env_vars.items():
                content += f'''        - name: {key}
          value: "{value}"
'''
        
        content += '''        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: ''' + name + '''
  labels:
    app: mayskull
    component: ''' + name + '''
spec:
  selector:
    app: mayskull
    component: ''' + name + '''
  ports:
  - port: 8000
    targetPort: 8000
    name: http
  - port: 50051
    targetPort: 50051
    name: grpc
  type: ClusterIP
'''
        
        template = GeneratedTemplate(
            template_id=uuid4(),
            name=f"{name}-k8s-deployment",
            target=DeploymentTarget.KUBERNETES,
            format="yaml",
            content=content,
            created_at=datetime.utcnow(),
            metadata={"replicas": replicas, "version": version, **(metadata or {})}
        )
        
        self.generated_templates[template.template_id] = template
        return template
    
    def generate_helm_chart(
        self,
        name: str,
        version: str,
        app_version: str,
        description: str = "MaySkull AI OS deployment",
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedTemplate:
        """Generate Helm chart"""
        chart_yaml = f'''apiVersion: v2
name: {name}
description: {description}
type: application
version: {version}
appVersion: "{app_version}"
keywords:
  - mayskull
  - ai
  - llm
  - os
maintainers:
  - name: MaySkull Team
    email: team@mayskull.ai
'''
        
        values_yaml = f'''# MaySkull {name} Helm Chart Values

replicaCount: 3

image:
  repository: mayskull/{name}
  pullPolicy: IfNotPresent
  tag: "{app_version}"

service:
  type: ClusterIP
  httpPort: 8000
  grpcPort: 50051

resources:
  requests:
    memory: "2Gi"
    cpu: "1"
  limits:
    memory: "8Gi"
    cpu: "4"

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
  targetMemoryUtilizationPercentage: 80

mayskull:
  version: "{app_version}"
  mode: production
  logLevel: info
  
persistence:
  enabled: true
  storageClass: ""
  accessMode: ReadWriteOnce
  size: 20Gi
'''
        
        content = f"# Chart.yaml\n{chart_yaml}\n---\n# values.yaml\n{values_yaml}"
        
        template = GeneratedTemplate(
            template_id=uuid4(),
            name=f"{name}-helm-chart",
            target=DeploymentTarget.KUBERNETES,
            format="helm",
            content=content,
            created_at=datetime.utcnow(),
            metadata={"version": version, "app_version": app_version, **(metadata or {})}
        )
        
        self.generated_templates[template.template_id] = template
        return template
    
    def generate_docker_compose(
        self,
        name: str,
        version: str,
        services: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedTemplate:
        """Generate Docker Compose file"""
        services = services or ["core", "api", "memory"]
        
        content = f'''version: "3.9"

services:
'''
        
        for i, service in enumerate(services):
            port_base = 8000 + i
            content += f'''  mayskull-{service}:
    image: mayskull/{service}:{version}
    container_name: mayskull-{service}
    restart: unless-stopped
    ports:
      - "{port_base}:{port_base}"
    environment:
      - MAYSKULL_VERSION={version}
      - MAYSKULL_SERVICE={service}
      - MAYSKULL_MODE=production
    volumes:
      - mayskull-{service}-data:/data
    networks:
      - mayskull-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:{port_base}/health"]
      interval: 30s
      timeout: 10s
      retries: 3

'''
        
        content += '''networks:
  mayskull-network:
    driver: bridge

volumes:
'''
        
        for service in services:
            content += f'''  mayskull-{service}-data:
'''
        
        template = GeneratedTemplate(
            template_id=uuid4(),
            name=f"{name}-docker-compose",
            target=DeploymentTarget.CONTAINER,
            format="docker-compose",
            content=content,
            created_at=datetime.utcnow(),
            metadata={"services": services, "version": version, **(metadata or {})}
        )
        
        self.generated_templates[template.template_id] = template
        return template
    
    def generate_terraform_aws(
        self,
        name: str,
        version: str,
        region: str = "us-east-1",
        instance_type: str = "t3.xlarge",
        min_size: int = 2,
        max_size: int = 10,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedTemplate:
        """Generate Terraform configuration for AWS"""
        content = f'''# MaySkull {name} Terraform Configuration - AWS
# Version: {version}

terraform {{
  required_version = ">= 1.0"
  required_providers {{
    aws = {{
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }}
  }}
}}

provider "aws" {{
  region = "{region}"
}}

# Variables
variable "mayskull_version" {{
  description = "MaySkull version"
  type        = string
  default     = "{version}"
}}

variable "environment" {{
  description = "Deployment environment"
  type        = string
  default     = "production"
}}

# VPC
module "vpc" {{
  source = "terraform-aws-modules/vpc/aws"
  name   = "mayskull-{name}-vpc"
  cidr   = "10.0.0.0/16"
  
  azs             = ["{region}a", "{region}b", "{region}c"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
  
  enable_nat_gateway = true
  single_nat_gateway = false
  
  tags = {{
    Application = "mayskull"
    Component   = "{name}"
    Version     = var.mayskull_version
    Environment = var.environment
  }}
}}

# EKS Cluster
module "eks" {{
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 19.0"
  
  cluster_name    = "mayskull-{name}"
  cluster_version = "1.28"
  
  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets
  
  eks_managed_node_groups = {{
    mayskull_nodes = {{
      min_size     = {min_size}
      max_size     = {max_size}
      desired_size = {min_size}
      
      instance_types = ["{instance_type}"]
      capacity_type  = "ON_DEMAND"
      
      labels = {{
        Application = "mayskull"
        Component   = "{name}"
      }}
    }}
  }}
  
  tags = {{
    Application = "mayskull"
    Component   = "{name}"
    Version     = var.mayskull_version
  }}
}}

# Outputs
output "cluster_endpoint" {{
  description = "EKS cluster endpoint"
  value       = module.eks.cluster_endpoint
}}

output "cluster_name" {{
  description = "EKS cluster name"
  value       = module.eks.cluster_name
}}
'''
        
        template = GeneratedTemplate(
            template_id=uuid4(),
            name=f"{name}-terraform-aws",
            target=DeploymentTarget.AWS,
            format="terraform",
            content=content,
            created_at=datetime.utcnow(),
            metadata={"region": region, "instance_type": instance_type, **(metadata or {})}
        )
        
        self.generated_templates[template.template_id] = template
        return template
    
    def generate_ansible_playbook(
        self,
        name: str,
        version: str,
        hosts: str = "mayskull_servers",
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedTemplate:
        """Generate Ansible playbook"""
        content = f'''---
# MaySkull {name} Ansible Playbook
# Version: {version}

- name: Deploy MaySkull {name}
  hosts: {hosts}
  become: yes
  vars:
    mayskull_version: "{version}"
    mayskull_component: "{name}"
    mayskull_user: mayskull
    mayskull_group: mayskull
    mayskull_home: /opt/mayskull
    mayskull_data: /var/lib/mayskull
    mayskull_logs: /var/log/mayskull

  tasks:
    - name: Create MaySkull group
      group:
        name: "{{{{ mayskull_group }}}}"
        state: present

    - name: Create MaySkull user
      user:
        name: "{{{{ mayskull_user }}}}"
        group: "{{{{ mayskull_group }}}}"
        home: "{{{{ mayskull_home }}}}"
        shell: /bin/bash
        system: yes
        create_home: yes

    - name: Create MaySkull directories
      file:
        path: "{{{{ item }}}}"
        state: directory
        owner: "{{{{ mayskull_user }}}}"
        group: "{{{{ mayskull_group }}}}"
        mode: '0755'
      loop:
        - "{{{{ mayskull_home }}}}"
        - "{{{{ mayskull_data }}}}"
        - "{{{{ mayskull_logs }}}}"

    - name: Download MaySkull package
      get_url:
        url: "https://releases.mayskull.ai/{{{{ mayskull_version }}}}/mayskull-{{{{ mayskull_component }}}}.tar.gz"
        dest: "/tmp/mayskull-{{{{ mayskull_component }}}}.tar.gz"
        checksum: "sha256:https://releases.mayskull.ai/{{{{ mayskull_version }}}}/mayskull-{{{{ mayskull_component }}}}.tar.gz.sha256"

    - name: Extract MaySkull package
      unarchive:
        src: "/tmp/mayskull-{{{{ mayskull_component }}}}.tar.gz"
        dest: "{{{{ mayskull_home }}}}"
        remote_src: yes
        owner: "{{{{ mayskull_user }}}}"
        group: "{{{{ mayskull_group }}}}"

    - name: Configure MaySkull
      template:
        src: mayskull-config.yaml.j2
        dest: "{{{{ mayskull_home }}}}/config/mayskull.yaml"
        owner: "{{{{ mayskull_user }}}}"
        group: "{{{{ mayskull_group }}}}"
        mode: '0640'
      notify: Restart MaySkull

    - name: Create MaySkull systemd service
      template:
        src: mayskull.service.j2
        dest: /etc/systemd/system/mayskull-{{{{ mayskull_component }}}}.service
        mode: '0644'
      notify:
        - Reload systemd
        - Restart MaySkull

    - name: Enable and start MaySkull service
      systemd:
        name: mayskull-{{{{ mayskull_component }}}}
        enabled: yes
        state: started

  handlers:
    - name: Reload systemd
      systemd:
        daemon_reload: yes

    - name: Restart MaySkull
      systemd:
        name: mayskull-{{{{ mayskull_component }}}}
        state: restarted
'''
        
        template = GeneratedTemplate(
            template_id=uuid4(),
            name=f"{name}-ansible-playbook",
            target=DeploymentTarget.VM,
            format="ansible",
            content=content,
            created_at=datetime.utcnow(),
            metadata={"hosts": hosts, "version": version, **(metadata or {})}
        )
        
        self.generated_templates[template.template_id] = template
        return template
    
    def save_template(self, template: GeneratedTemplate) -> Path:
        """Save template to file"""
        ext_map = {
            "yaml": ".yaml",
            "helm": ".yaml",
            "docker-compose": ".yaml",
            "terraform": ".tf",
            "ansible": ".yaml"
        }
        
        ext = ext_map.get(template.format, ".txt")
        output_path = self.output_dir / f"{template.name}{ext}"
        
        with open(output_path, "w") as f:
            f.write(template.content)
        
        return output_path
    
    def generate_all_templates(
        self,
        name: str,
        version: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, GeneratedTemplate]:
        """Generate all deployment templates"""
        templates = {}
        
        templates["kubernetes"] = self.generate_kubernetes_deployment(name, version, metadata=metadata)
        templates["helm"] = self.generate_helm_chart(name, version, version, metadata=metadata)
        templates["docker-compose"] = self.generate_docker_compose(name, version, metadata=metadata)
        templates["terraform-aws"] = self.generate_terraform_aws(name, version, metadata=metadata)
        templates["ansible"] = self.generate_ansible_playbook(name, version, metadata=metadata)
        
        return templates
