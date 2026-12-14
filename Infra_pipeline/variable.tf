variable "resource_group_name" {
  type        = string
  description = "Resource group name in your Azure subscription."
}

variable "vnet_name" {
  type = string
}

variable "vnet_address_space" {
  type    = list(string)
  default = ["10.0.0.0/16"]
}

variable "aks_subnet_name" {
  type = string
}

variable "aks_subnet_prefix" {
  type    = list(string)
  default = ["10.0.1.0/24"]
}

variable "aks_name" {
  type = string
}

variable "node_count" {
  type = number
}

variable "node_vm_size" {
  type = string
}

variable "postgres_subnet_name" {
  description = "Dedicated PostgreSQL subnet"
  type        = string
}

variable "postgres_subnet_prefix" {
  description = "PostgreSQL subnet address range"
  type        = list(string)
  default     = ["10.0.2.0/24"]
}

variable "postgres_server_name" {
  description = "Globally unique PostgreSQL server name"
  type        = string
}

variable "postgres_admin_username" {
  description = "PostgreSQL administrator username"
  type        = string
}

variable "postgres_admin_password" {
  description = "PostgreSQL administrator password"
  type        = string
  default = "vinay@123456"
  sensitive   = true
}

variable "postgres_database_name" {
  description = "Application database name"
  type        = string
}