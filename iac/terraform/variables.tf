variable "project_id" {
  description = "Google Cloud project ID with billing enabled."
  type        = string
}

variable "region" {
  description = "GCP region for the VM, network, and static IP."
  type        = string
  default     = "europe-west1"
}

variable "zone" {
  description = "GCP zone for the VM and persistent data disk."
  type        = string
  default     = "europe-west1-b"
}

variable "machine_type" {
  description = "Compute Engine machine type."
  type        = string
  default     = "e2-standard-2"
}

variable "subnet_cidr" {
  description = "Private IPv4 range for the application subnet."
  type        = string
  default     = "10.10.0.0/24"
}

variable "data_disk_size_gb" {
  description = "Size of the persistent disk for PostgreSQL and model artifacts."
  type        = number
  default     = 100

  validation {
    condition     = var.data_disk_size_gb >= 50
    error_message = "The persistent data disk must be at least 50 GB."
  }
}

variable "ssh_user" {
  description = "Linux username associated with the SSH public key."
  type        = string
  default     = "deploy"
}

variable "ssh_public_key" {
  description = "Public SSH key to install on the VM. Never put a private key here."
  type        = string

  validation {
    condition     = can(regex("^(ssh-ed25519|ssh-rsa|ecdsa-sha2-nistp)", trimspace(var.ssh_public_key)))
    error_message = "Provide a valid OpenSSH public key."
  }
}

variable "ssh_source_cidr" {
  description = "Public source CIDR allowed to SSH to the VM (use your IP with /32)."
  type        = string

  validation {
    condition     = can(cidrnetmask(var.ssh_source_cidr))
    error_message = "ssh_source_cidr must be a valid IPv4 CIDR range."
  }
}
