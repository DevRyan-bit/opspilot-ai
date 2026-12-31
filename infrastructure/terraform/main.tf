terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# Local-first example: manage Docker resources via Terraform (no cloud).
# Requires Docker daemon access. This does NOT create cloud resources.
provider "docker" {}

variable "sample_app_image" {
  type    = string
  default = "opspilot-sample-app:latest"
}

resource "docker_network" "opspilot" {
  name = "opspilot-terraform-net"
}

resource "docker_container" "sample_app" {
  name  = "opspilot-sample-app-tf"
  image = var.sample_app_image
  networks_advanced {
    name = docker_network.opspilot.name
  }
  ports {
    internal = 8081
    external = 8082
  }
  env = ["FAIL_MODE=false"]
}

output "sample_app_url" {
  value = "http://localhost:8082/health"
}
