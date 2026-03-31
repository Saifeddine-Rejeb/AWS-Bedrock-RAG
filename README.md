# Intelligent Querying System on AWS Bedrock

[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-FF9900?logo=amazonaws&logoColor=white)](https://aws.amazon.com/bedrock/)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-844FBA?logo=terraform&logoColor=white)](https://www.terraform.io/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

This project deploys an end-to-end Retrieval-Augmented Generation (RAG) system on AWS. It provisions infrastructure with Terraform, stores and indexes technical documents, and serves a Streamlit chat interface that answers user questions using Amazon Bedrock and a Bedrock Knowledge Base backed by Aurora PostgreSQL.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
```

PowerShell alternative:

```powershell
Copy-Item .env.example .env
```

```bash
cd stack1
terraform init
terraform apply
```

```bash
cd ../stack2
# Replace placeholders in stack2/main.tf with stack1 outputs
terraform init
terraform apply
```

```bash
python scripts/upload_s3.py
streamlit run app.py
```

## Solution Overview

The system is split into two Terraform stacks and a Python application layer:

1. Stack 1 provisions foundational infrastructure:
   - VPC and networking
   - Aurora PostgreSQL Serverless v2
   - S3 bucket for source documents

2. Stack 2 provisions GenAI components:
   - Amazon Bedrock Knowledge Base (vector configuration)
   - Bedrock data source linked to S3
   - IAM role and policies required for Bedrock, RDS Data API, and Secrets Manager

3. Application layer:
   - Document upload utility to push files to S3
   - Streamlit chat app for querying the knowledge base and generating responses

## Key Capabilities

- Infrastructure as Code deployment for networking, storage, database, and Bedrock components
- Document ingestion pipeline from local files into S3
- Vector-backed retrieval via Bedrock Knowledge Base with Aurora PostgreSQL storage
- Interactive chat interface with configurable model and generation parameters
- Prompt validation layer before retrieval and response generation

## Architecture

![Architecture Diagram](Screenshots/architecture_diagram.png)

## Application Interface

![Chat Application](Screenshots/app_interface.png)

## AWS Services Used

- Amazon Bedrock Runtime
- Amazon Bedrock Knowledge Bases
- Amazon Aurora PostgreSQL Serverless v2
- AWS Secrets Manager
- Amazon S3
- Amazon VPC
- AWS IAM

## Repository Structure

```text
.
|-- app.py
|-- bedrock_utils.py
|-- requirements.txt
|-- stack1/
|   |-- main.tf
|   |-- outputs.tf
|   `-- variables.tf
|-- stack2/
|   |-- main.tf
|   |-- outputs.tf
|   `-- variables.tf
|-- modules/
|   |-- database/
|   |-- bedrock_kb/
|-- scripts/
|   |-- aurora_sql.sql
|   `-- upload_s3.py
|-- spec-sheets/
`-- Screenshots/
```

## Prerequisites

- AWS account with permissions for VPC, RDS, S3, IAM, Bedrock, and Secrets Manager
- AWS CLI configured locally
- Terraform 1.x
- Python 3.10+

## Local Setup

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Create the environment file:

```bash
cp .env.example .env
```

PowerShell alternative:

```powershell
Copy-Item .env.example .env
```

3. Update .env with your values:

- AWS_REGION
- BEDROCK_KB_ID
- DEFAULT_MODEL_ID
- DEFAULT_TEMPERATURE
- DEFAULT_TOP_P
- S3_UPLOAD_FOLDER
- S3_BUCKET_NAME
- S3_PREFIX

Important:

- `S3_BUCKET_NAME` must be the plain bucket name (for example, `bedrock-kb-123456789012`), not an ARN.

## Infrastructure Deployment

### 1) Deploy Stack 1 (networking, Aurora, S3)

```bash
cd stack1
terraform init
terraform plan
terraform apply
```

After deployment, capture these outputs from stack1/outputs.tf:

- aurora_arn
- aurora_endpoint
- rds_secret_arn
- s3_bucket_name

Note:

- `s3_bucket_name` is exposed as an S3 ARN by the current Terraform output naming (for example, `arn:aws:s3:::bedrock-kb-123456789012`).
- Use that ARN for `stack2/main.tf` placeholder `[your_s3_bucket_arn_goes_here]`.
- For `.env` variable `S3_BUCKET_NAME`, use only the bucket name portion (`bedrock-kb-123456789012`).

### 2) Configure Stack 2 with Stack 1 outputs

Edit stack2/main.tf and replace placeholders:

- [your_aurora_arn_goes_here] -> aurora_arn
- [your_aurora_endpoint_goes_here] -> aurora_endpoint
- [your_rds_secret_arn_goes_here] -> rds_secret_arn
- [your_s3_bucket_arn_goes_here] -> s3_bucket_name

Then deploy stack2:

```bash
cd ../stack2
terraform init
terraform plan
terraform apply
```

## Database Preparation

Create the schema and vector index in Aurora PostgreSQL using scripts/aurora_sql.sql.

The SQL creates:

- vector extension
- bedrock_integration schema
- bedrock_user role
- bedrock_integration.bedrock_kb table
- HNSW index on embedding column

## Document Ingestion

Place source documents in spec-sheets/ and run:

```bash
python scripts/upload_s3.py
```

The uploader reads these environment variables:

- S3_UPLOAD_FOLDER
- S3_BUCKET_NAME
- S3_PREFIX

## Sync the Knowledge Base Data Source

After uploading documents, trigger a data source sync for the Bedrock Knowledge Base in AWS so the new content is indexed and queryable.

## Run the Chat Application

Start the Streamlit app:

```bash
streamlit run app.py
```

The sidebar allows configuring:

- LLM model
- Knowledge Base ID
- temperature
- top_p

## Prompt Guardrail Behavior

The app includes a lightweight prompt validation function before retrieval/generation. If validation fails, the app returns a safe fallback response.

## Troubleshooting

- Bedrock access issues:
  - Verify model access in your AWS account and region.
  - Confirm IAM permissions for Bedrock Runtime and Bedrock Knowledge Bases APIs.

- Knowledge base retrieval returns empty results:
  - Confirm data source sync completed successfully.
  - Check that S3 documents exist under the expected prefix.

- Database or RDS Data API errors:
  - Validate Stack 2 placeholders were replaced correctly.
  - Verify Secrets Manager ARN and Aurora ARN match Stack 1 outputs.

- Upload script failures:
  - Ensure S3_BUCKET_NAME is set in .env.
  - Confirm IAM permissions include s3:PutObject for the bucket.

## Notes

- Sensitive values should stay out of source control.
- Use .env for local app/runtime configuration.
- Terraform state may still contain sensitive values; use secure state storage and access controls in shared environments.

## Security

- Do not commit `.env`, `.tfvars`, Terraform state files, or secrets.
- Use least-privilege IAM permissions for Bedrock, S3, RDS Data API, and Secrets Manager.
- Prefer encrypted remote Terraform state with restricted access for team environments.

## Contributing

Contributions are welcome. Please open an issue first for significant changes, then submit a pull request with a clear description of the update.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
