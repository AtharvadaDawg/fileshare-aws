# FileShare - Serverless File Sharing on AWS

Upload any file, get a short shareable link. Link auto-expires in 24 hours. No accounts needed.

## Live Demo
https://d18xonjip8impa.cloudfront.net

## Architecture
![Architecture](architecture.png)

\\\
User → CloudFront → S3 (frontend)
User → API Gateway → Lambda → DynamoDB
                  → S3 (file storage)
\\\

## AWS Services Used
- S3 - File storage + static frontend hosting + lifecycle auto-delete
- Lambda - Presigned URL generation + redirect logic (Python 3.11)
- API Gateway - HTTP REST endpoints
- DynamoDB - Metadata store with TTL auto-expiry (24hrs)
- CloudFront - CDN for frontend
- IAM - Least privilege roles per function
- CloudWatch - Logs and error monitoring

## How It Works
1. User uploads a file via the frontend
2. Frontend calls POST /upload on API Gateway
3. Lambda generates a presigned S3 URL and saves metadata to DynamoDB
4. Frontend uploads file directly to S3 (never touches the server)
5. User gets a short share link
6. Recipient clicks link → Lambda fetches from DynamoDB → redirects to presigned download URL
7. After 24hrs → DynamoDB TTL deletes the record, S3 lifecycle policy deletes the file

## Setup & Deployment

### Prerequisites
- AWS CLI configured
- Python 3.11

### Deploy
\\\ash
# Create S3 bucket
aws s3api create-bucket --bucket fileshare-raw-yourname --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1

# Create DynamoDB table
aws dynamodb create-table --table-name files --attribute-definitions AttributeName=shortCode,AttributeType=S --key-schema AttributeName=shortCode,KeyType=HASH --billing-mode PAY_PER_REQUEST --region ap-south-1

# Deploy Lambda functions
zip lambda/upload.zip lambda/upload.py
zip lambda/download.zip lambda/download.py
aws lambda create-function --function-name fileshare-upload --runtime python3.11 --role YOUR_ROLE_ARN --handler upload.lambda_handler --zip-file fileb://lambda/upload.zip --region ap-south-1
aws lambda create-function --function-name fileshare-download --runtime python3.11 --role YOUR_ROLE_ARN --handler download.lambda_handler --zip-file fileb://lambda/download.zip --region ap-south-1
\\\

## Future Improvements
- [ ] Terraform IaC for one-command deploy
- [ ] Password protected links
- [ ] Upload progress percentage
- [ ] Email link via AWS SES
- [ ] File type validation + size limits
- [ ] Analytics dashboard with CloudWatch
