provider "aws" {
  region = "us-west-2"  
}

module "bedrock_kb" {
  source = "../modules/bedrock_kb" 

  knowledge_base_name        = "my-bedrock-kb"
  knowledge_base_description = "Knowledge base connected to Aurora Serverless database"

  aurora_arn        = "[your_aurora_arn_goes_here]"
  aurora_db_name    = "myapp"
  aurora_endpoint   = "[your_aurora_endpoint_goes_here]"
  aurora_table_name = "bedrock_integration.bedrock_kb"
  aurora_primary_key_field = "id"
  aurora_metadata_field = "metadata"
  aurora_text_field = "chunks"
  aurora_verctor_field = "embedding"
  aurora_username   = "dbadmin"
  aurora_secret_arn = "[your_rds_secret_arn_goes_here]"
  s3_bucket_arn = "[your_s3_bucket_arn_goes_here]"
}