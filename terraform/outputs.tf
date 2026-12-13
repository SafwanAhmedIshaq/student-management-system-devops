output "app_url" {
  description = "URL to access the deployed Student Management System in a browser"
  value       = "http://localhost:${var.app_external_port}"
}

output "web_container_name" {
  description = "Name of the running application container"
  value       = docker_container.web.name
}

output "db_container_name" {
  description = "Name of the running database container"
  value       = docker_container.db.name
}

output "network_name" {
  description = "Name of the Docker network joining the app and database"
  value       = docker_network.sms_network.name
}
