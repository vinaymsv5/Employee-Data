output "resource_group_name" {
  value = data.azurerm_resource_group.main.name
}

output "aks_cluster_name" {
  value = azurerm_kubernetes_cluster.main.name
}

output "aks_cluster_id" {
  value = azurerm_kubernetes_cluster.main.id
}

output "aks_subnet_id" {
  value = azurerm_subnet.main.id
}

output "log_analytics_workspace_id" {
  value = azurerm_log_analytics_workspace.main.id
}

output "postgres_server_name" {
  value = azurerm_postgresql_flexible_server.employee_postgres.name
}

output "postgres_server_fqdn" {
  value = azurerm_postgresql_flexible_server.employee_postgres.fqdn
}

output "postgres_database_name" {
  value = azurerm_postgresql_flexible_server_database.employee_db.name
}

output "postgres_subnet_id" {
  value = azurerm_subnet.postgres_subnet.id
}

output "postgres_private_dns_zone_id" {
  value = azurerm_private_dns_zone.postgres_dns.id
}