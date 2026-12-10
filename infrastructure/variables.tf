variable "location" {
  type        = string
  description = "Location of the resource group and modules"
}

variable "prefix" {
  type        = string
  description = "Prefix for module names"
}

variable "environment" {
  type        = string
  description = "Environment information"
}

variable "postfix" {
  type        = string
  description = "Postfix for module names"
}

variable "enable_aml_computecluster" {
  type        = bool
  description = "Variable to enable or disable AML compute cluster"
}

variable "enable_monitoring" {
  type        = bool
  description = "Variable to enable or disable Monitoring"
}

variable "monitoring_client_id" {
  type        = string
  default     = ""
  description = "Application ID of the separate ADX collector identity"
}

variable "monitoring_tenant_id" {
  type        = string
  default     = ""
  description = "Tenant of the ADX collector identity"
}

variable "monitoring_client_secret" {
  type        = string
  default     = ""
  description = "Password of the ADX collector identity"
  sensitive   = true
  ephemeral   = true
}

variable "monitoring_secret_version" {
  type        = number
  default     = 1
  description = "Increment when rotating the collector password"
}
