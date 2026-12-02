terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}
provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}
variable "subscription_id" { type = string }
variable "location" {
  type    = string
  default = "eastus"
}
variable "name" {
  type    = string
  default = "enterprise-data-ai-dev"
}
variable "storage_account_name" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.storage_account_name))
    error_message = "Use a globally unique 3-24 character lowercase alphanumeric storage name."
  }
}
variable "budget_usd" {
  type    = number
  default = 5
  validation {
    condition     = var.budget_usd > 0 && var.budget_usd <= 100
    error_message = "Development budget must be greater than zero and no more than 100 USD."
  }
}
variable "budget_start_date" {
  type        = string
  description = "First day of the current billing month, e.g. 2026-12-01T00:00:00Z"
}
variable "budget_email" { type = string }
resource "azurerm_resource_group" "platform" {
  name     = var.name
  location = var.location
  tags     = { environment = "development", managed_by = "terraform", project = "enterprise-data-ai" }
}
resource "azurerm_storage_account" "lake" {
  name                            = var.storage_account_name
  resource_group_name             = azurerm_resource_group.platform.name
  location                        = azurerm_resource_group.platform.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  shared_access_key_enabled       = false
  public_network_access_enabled   = false
  allow_nested_items_to_be_public = false
  tags                            = azurerm_resource_group.platform.tags
  lifecycle { prevent_destroy = true }
}
resource "azurerm_consumption_budget_resource_group" "platform" {
  name              = "platform-budget"
  resource_group_id = azurerm_resource_group.platform.id
  amount            = var.budget_usd
  time_grain        = "Monthly"
  time_period { start_date = var.budget_start_date }
  notification {
    enabled        = true
    threshold      = 80
    operator       = "GreaterThan"
    contact_emails = [var.budget_email]
  }
  notification {
    enabled        = true
    threshold      = 100
    operator       = "GreaterThan"
    contact_emails = [var.budget_email]
  }
}
output "lake_id" { value = azurerm_storage_account.lake.id }
