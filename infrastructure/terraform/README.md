# Terraform (Local Docker Example)

This configuration demonstrates Infrastructure as Code using the Docker provider to run the sample app locally. **No cloud resources are created.**

## Usage
```bash
cd infrastructure/terraform
terraform init
terraform apply -var="sample_app_image=opspilot-sample-app:latest"
# verify
curl http://localhost:8082/health
terraform destroy
```
Requires Terraform and a running Docker daemon. For cloud infrastructure, adapt providers/modules explicitly and review costs/permissions before applying.
