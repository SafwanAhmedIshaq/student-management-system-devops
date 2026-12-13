# Local Docker infrastructure for the Student Management System.
# Uses the kreuzwerker/docker provider so everything runs against the
# local Docker Engine -- no paid cloud account required.

resource "docker_network" "sms_network" {
  name = var.network_name
}

resource "docker_volume" "sms_db_data" {
  name = var.db_volume_name
}

resource "docker_image" "mysql" {
  name = "mysql:8.0"
}

resource "docker_image" "sms_app" {
  name = "${var.app_image_name}:${var.app_image_tag}"

  build {
    context = "${path.module}/../app"
  }
}

resource "docker_container" "db" {
  name  = "tf-sms-db"
  image = docker_image.mysql.image_id

  env = [
    "MYSQL_ROOT_PASSWORD=${var.db_root_password}",
    "MYSQL_DATABASE=${var.db_name}",
    "MYSQL_USER=${var.db_user}",
    "MYSQL_PASSWORD=${var.db_password}",
  ]

  networks_advanced {
    name = docker_network.sms_network.name
  }

  volumes {
    volume_name    = docker_volume.sms_db_data.name
    container_path = "/var/lib/mysql"
  }

  ports {
    internal = 3306
    external = var.db_external_port
  }
}

resource "docker_container" "web" {
  name  = "tf-sms-web"
  image = docker_image.sms_app.image_id

  env = [
    "DATABASE_URL=mysql+pymysql://${var.db_user}:${var.db_password}@tf-sms-db:3306/${var.db_name}",
  ]

  networks_advanced {
    name = docker_network.sms_network.name
  }

  ports {
    internal = 5000
    external = var.app_external_port
  }

  depends_on = [docker_container.db]
}
