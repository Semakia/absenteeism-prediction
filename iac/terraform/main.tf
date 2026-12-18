terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

resource "google_project_service" "compute" {
  project            = var.project_id
  service            = "compute.googleapis.com"
  disable_on_destroy = false
}

resource "google_project_service" "iam" {
  project            = var.project_id
  service            = "iam.googleapis.com"
  disable_on_destroy = false
}

resource "google_compute_network" "app" {
  name                    = "absenteeism-vpc"
  auto_create_subnetworks = false
  routing_mode            = "REGIONAL"

  depends_on = [google_project_service.compute]
}

resource "google_compute_subnetwork" "app" {
  name          = "absenteeism-subnet"
  ip_cidr_range = var.subnet_cidr
  region        = var.region
  network       = google_compute_network.app.id
}

resource "google_compute_firewall" "http" {
  name      = "absenteeism-allow-http"
  network   = google_compute_network.app.name
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["80"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["absenteeism-web"]
}

resource "google_compute_firewall" "ssh" {
  name      = "absenteeism-allow-ssh"
  network   = google_compute_network.app.name
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = [var.ssh_source_cidr]
  target_tags   = ["absenteeism-web"]
}

resource "google_compute_address" "app" {
  name         = "absenteeism-ip"
  region       = var.region
  address_type = "EXTERNAL"
  network_tier = "PREMIUM"

  depends_on = [google_project_service.compute]
}

resource "google_compute_disk" "data" {
  name                      = "absenteeism-data"
  type                      = "pd-balanced"
  zone                      = var.zone
  size                      = var.data_disk_size_gb
  physical_block_size_bytes = 4096

  lifecycle {
    prevent_destroy = true
  }

  depends_on = [google_project_service.compute]
}

resource "google_service_account" "vm" {
  account_id   = "absenteeism-vm"
  display_name = "Absenteeism application VM"

  depends_on = [google_project_service.iam]
}

resource "google_compute_instance" "app" {
  name         = "absenteeism-vm"
  machine_type = var.machine_type
  zone         = var.zone
  tags         = ["absenteeism-web"]

  boot_disk {
    initialize_params {
      image = "projects/ubuntu-os-cloud/global/images/family/ubuntu-2404-lts-amd64"
      size  = 30
      type  = "pd-balanced"
    }
  }

  attached_disk {
    source      = google_compute_disk.data.id
    device_name = google_compute_disk.data.name
    mode        = "READ_WRITE"
  }

  network_interface {
    subnetwork = google_compute_subnetwork.app.id

    access_config {
      nat_ip       = google_compute_address.app.address
      network_tier = "PREMIUM"
    }
  }

  service_account {
    email  = google_service_account.vm.email
    scopes = ["https://www.googleapis.com/auth/cloud-platform"]
  }

  metadata = {
    block-project-ssh-keys = "TRUE"
    ssh-keys                = "${var.ssh_user}:${trimspace(var.ssh_public_key)}"
  }

  metadata_startup_script = templatefile("${path.module}/startup.sh.tftpl", {
    data_disk_name = google_compute_disk.data.name
  })

  depends_on = [
    google_project_service.compute,
    google_compute_firewall.http,
    google_compute_firewall.ssh,
  ]
}
