terraform {
  required_version = ">= 1.11, < 2.0"

  backend "azurerm" {}
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.55.0"
    }
  }
}

provider "azurerm" {
  features {}
  resource_provider_registrations = "none"
}