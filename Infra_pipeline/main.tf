data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

resource "azurerm_virtual_network" "main" {
  name                = var.vnet_name
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name
  address_space       = var.vnet_address_space
}

resource "azurerm_subnet" "main" {
  name                 = var.aks_subnet_name
  resource_group_name  = data.azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = var.aks_subnet_prefix
}

resource "azurerm_subnet" "postgres_subnet" {
  name                 = var.postgres_subnet_name
  resource_group_name  = data.azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name

  address_prefixes = var.postgres_subnet_prefix

  delegation {
    name = "postgres-flexible-server-delegation"

    service_delegation {
      name = "Microsoft.DBforPostgreSQL/flexibleServers"

      actions = [
        "Microsoft.Network/virtualNetworks/subnets/join/action"
      ]
    }
  }
}

resource "azurerm_private_dns_zone" "postgres_dns" {
  name                = "${var.postgres_server_name}.postgres.database.azure.com"
  resource_group_name = data.azurerm_resource_group.main.name
}

resource "azurerm_private_dns_zone_virtual_network_link" "postgres_dns_link" {
  name                  = "employee-postgres-dns-link"
  private_dns_zone_id = azurerm_private_dns_zone.postgres_dns.id
  virtual_network_id    = azurerm_virtual_network.main.id

  registration_enabled = false
}

resource "azurerm_postgresql_flexible_server" "employee_postgres" {
  name                = var.postgres_server_name
  resource_group_name = data.azurerm_resource_group.main.name
  location            = data.azurerm_resource_group.main.location

  version = "16"

  delegated_subnet_id = azurerm_subnet.postgres_subnet.id
  private_dns_zone_id = azurerm_private_dns_zone.postgres_dns.id

  public_network_access_enabled = false

  administrator_login    = var.postgres_admin_username
  administrator_password = var.postgres_admin_password

  storage_mb            = 32768
  sku_name              = "B_Standard_B1ms"
  backup_retention_days = 7

  depends_on = [
    azurerm_private_dns_zone_virtual_network_link.postgres_dns_link
  ]

  tags = {
    environment = "learning"
    project     = "employee-management"
  }
}

resource "azurerm_postgresql_flexible_server_database" "employee_db" {
  name      = var.postgres_database_name
  server_id = azurerm_postgresql_flexible_server.employee_postgres.id

  charset   = "UTF8"
  collation = "en_US.utf8"
}

resource "azurerm_log_analytics_workspace" "main" {
  name                = "employee-aks-logs"
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name

  sku               = "PerGB2018"
  retention_in_days = 30
}

resource "azurerm_kubernetes_cluster" "main" {
  name                = var.aks_name
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name

  dns_prefix = "employee-aks-dns"

  default_node_pool {
    name           = "default"
    node_count     = var.node_count
    vm_size        = var.node_vm_size
    vnet_subnet_id = azurerm_subnet.main.id
  }

  identity {
    type = "SystemAssigned"
  }

  node_provisioning_profile {
    mode = "Auto"
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"

    pod_cidr          = "10.244.0.0/16"
    service_cidr      = "10.2.0.0/16"
    dns_service_ip    = "10.2.0.10"
    load_balancer_sku = "standard"
  }

  // oms_agent {
  //   log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id
  // }

  tags = {
    environment = "learning"
    project     = "employee-management"
  }
}