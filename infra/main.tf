terraform {
  required_providers {
    aws     = { source = "hashicorp/aws" }
    archive = { source = "hashicorp/archive" }
  }
}
provider "aws" { region = var.region }
variable "region" { default = "eu-west-1" }
variable "model_id" { default = "" }

data "archive_file" "code" {
  type        = "zip"
  source_dir  = "${path.module}/.."
  output_path = "${path.module}/build.zip"
  excludes    = ["infra", "tests", ".github", ".git", "README.md"]
}
resource "aws_iam_role" "fn" {
  name = "helpdesk-assistant"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "lambda.amazonaws.com" } }] })
}
resource "aws_iam_role_policy_attachment" "logs" {
  role       = aws_iam_role.fn.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}
resource "aws_iam_role_policy" "bedrock" {
  role = aws_iam_role.fn.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect = "Allow", Action = "bedrock:InvokeModel", Resource = "*" }] })
}
resource "aws_lambda_function" "fn" {
  function_name    = "helpdesk-assistant"
  role             = aws_iam_role.fn.arn
  runtime          = "python3.13"
  handler          = "app.assistant.handler"
  filename         = data.archive_file.code.output_path
  source_code_hash = data.archive_file.code.output_base64sha256
  timeout          = 30
  environment { variables = { MODEL_ID = var.model_id } }
}