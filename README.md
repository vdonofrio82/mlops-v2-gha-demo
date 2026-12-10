# Azure MLOps (v2) solution accelerator

[Main README file](https://github.com/Azure/mlops-v2/blob/main/README.md)

## Terraform infrastructure workflow

In **Actions → tf-gha-deploy-infra.yml → Run workflow**, select `main`.
The default, **verify**, uses the service principal credentials in the
`AZURE_CREDENTIALS` Actions secret and verifies that the login targets the
subscription in `ARM_SUBSCRIPTION_ID`. It does not access Terraform state or
change Azure resources.
Select **plan** to preview Terraform changes without applying them. Select
**deploy** explicitly to plan and apply the configuration in `config-infra-prod.yml`.

Set `AZURE_CREDENTIALS` to the complete, valid JSON output from
`az ad sp create-for-rbac --json-auth`, and set `ARM_SUBSCRIPTION_ID` to that
credential's subscription. `ARM_CLIENT_ID`, `ARM_CLIENT_SECRET`, and
`ARM_TENANT_ID` are not used by this workflow's authentication. The JSON
contains a long-lived client secret: never commit it, print it in workflow
logs, or share it. This existing secret-based login does not require GitHub
OIDC federation. Migrating to OIDC later requires a federated credential on
the app registration associated with the same client ID.

Before the first Deploy run, have an Azure administrator:

- Provision the state resource group, storage account, and blob container from
  `config-infra-prod.yml` (`rg-mlopslite-ao04test-tf`, `stmlopsliteao04testtf`,
  `default` with the current values). Grant the deployment identity **Storage
  Blob Data Contributor** at the state container, not the subscription. Retain
  the existing container and blob key if you already have Terraform state.
- Register the resource providers used by the configuration, including
  `Microsoft.MachineLearningServices`, `Microsoft.Storage`, `Microsoft.KeyVault`,
  `Microsoft.Insights`, `Microsoft.ContainerRegistry`, and `Microsoft.Kusto`
  when monitoring is enabled. Grant **Contributor** in the dedicated workload
  resource group for the resources Terraform manages. If an administrator creates
  the workload group (`rg-mlopslite-ao04test` with the current config), import it
  into the configured backend at `module.resource_group.azurerm_resource_group.adl_rg`
  before Deploy; the workflow does not assign itself roles.
- If monitoring is enabled, set `ADX_COLLECTOR_CLIENT_ID`, `ADX_COLLECTOR_TENANT_ID`,
  and `ADX_COLLECTOR_CLIENT_SECRET` for a separate, authorized Azure Data Explorer
  collector identity. To rotate the collector password, update its GitHub secret
  and increment the `ADX_COLLECTOR_SECRET_VERSION` Actions variable (initially `1`).
  Terraform writes the password to Key Vault without putting it in the plan or state.
  If older state versions contain a password, rotate that password and handle those
  state versions according to your retention policy.
