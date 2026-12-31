terraform {
  required_version = ">= 1.6.0"
}

variable "vnet_cidr" {
  description = "Example Azure virtual network address space. A /20 leaves 16 /24 slots."
  type        = string
  default     = "10.240.0.0/20"

  validation {
    condition     = try(cidrnetmask(var.vnet_cidr) == "255.255.240.0" && split("/", var.vnet_cidr)[0] == cidrhost(var.vnet_cidr, 0), false)
    error_message = "Use an aligned IPv4 /20."
  }
}

locals {
  # Explicit slots prevent alphabetical reordering from renumbering subnets.
  slots = { management = 0, workers = 1, services = 2 }
}

output "subnets" {
  value = { for role, slot in local.slots : role => cidrsubnet(var.vnet_cidr, 4, slot) }
}
