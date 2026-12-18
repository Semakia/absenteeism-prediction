output "public_ip" {
  description = "Static external IPv4 address for the application."
  value       = google_compute_address.app.address
}

output "instance_name" {
  description = "Compute Engine VM name."
  value       = google_compute_instance.app.name
}

output "zone" {
  description = "Compute Engine VM zone."
  value       = var.zone
}
