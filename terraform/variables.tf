variable "network_name" {
  description = "Name of the Docker network connecting the app and database containers"
  type        = string
  default     = "sms-network"
}

variable "db_volume_name" {
  description = "Name of the Docker volume used for MySQL data persistence"
  type        = string
  default     = "sms-db-data"
}

variable "app_image_name" {
  description = "Name to tag the built application image with"
  type        = string
  default     = "student-management-system"
}

variable "app_image_tag" {
  description = "Tag for the application image"
  type        = string
  default     = "latest"
}

variable "db_name" {
  description = "MySQL database name"
  type        = string
  default     = "student_db"
}

variable "db_user" {
  description = "MySQL application user"
  type        = string
  default     = "sms_user"
}

variable "db_password" {
  description = "Password for the MySQL application user"
  type        = string
  default     = "sms_pass"
  sensitive   = true
}

variable "db_root_password" {
  description = "Password for the MySQL root user"
  type        = string
  default     = "rootpass"
  sensitive   = true
}

variable "db_external_port" {
  description = "Host port mapped to the MySQL container's port 3306"
  type        = number
  default     = 3307
}

variable "app_external_port" {
  description = "Host port mapped to the Flask application container's port 5000"
  type        = number
  default     = 5050
}
