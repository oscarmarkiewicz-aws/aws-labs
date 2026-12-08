# AWS Hands-On Labs

I'm a full-stack developer (PHP, Drupal, JS/TS) moving into cloud and DevOps engineering. These are the hands-on labs I built and documented while preparing for the **AWS Certified Solutions Architect – Associate (SAA-C03)** exam.

Each lab folder has a `README.md` with the goal, click-by-click (or CLI) steps, screenshots, notes on what I learned, and a cleanup checklist.

## Labs

| # | Lab | AWS services | Folder |
|---|-----|--------------|--------|
| 01 | IAM + EC2 Web Server (Console) | IAM, EC2, Security Groups | [lab-01-iam-ec2-console](lab-01-iam-ec2-console/) |
| 02 | IAM + EC2 from the AWS CLI | AWS CLI, IAM, EC2, SSM Parameter Store | [lab-02-ec2-cli](lab-02-ec2-cli/) |
| 03 | EBS, Snapshots & AMI | EC2, EBS, Snapshots, Recycle Bin, AMI | [lab-03-ebs-snapshots-ami](lab-03-ebs-snapshots-ami/) |
| 04 | EFS Shared File System | EFS, EC2, Security Groups | [lab-04-efs](lab-04-efs/) |
| 05 | ALB + Target Group + Listener Rules | ELB (ALB), EC2 | [lab-05-alb-path-routing](lab-05-alb-path-routing/) |
| 06 | ALB + ASG + Launch Template + Scaling Policy | ELB (ALB), Auto Scaling, EC2, CloudWatch | [lab-06-alb-asg-scaling](lab-06-alb-asg-scaling/) |
| 07 | RDS MySQL | RDS (MySQL), Read Replicas, Snapshots | [lab-07-rds-mysql](lab-07-rds-mysql/) |
| 08 | ElastiCache Redis | ElastiCache (Redis OSS), EC2 | [lab-08-elasticache-redis](lab-08-elasticache-redis/) |
| 09 | Route 53: Routing Policies + Domain | Route 53, ALB, EC2 | [lab-09-route53-routing-policies](lab-09-route53-routing-policies/) |
| 09.5 | Elastic Beanstalk | Elastic Beanstalk, CloudFormation, EC2, ASG | [lab-09.5-elastic-beanstalk](lab-09.5-elastic-beanstalk/) |
| 10 | S3 Versioning & Lifecycle | S3 | [lab-10-s3-versioning-lifecycle](lab-10-s3-versioning-lifecycle/) |
| 11 | S3 Static Website Hosting | S3 (website hosting, bucket policy, CORS) | [lab-11-s3-static-website](lab-11-s3-static-website/) |
| 12 | S3 Cross-Region Replication | S3 (CRR), IAM | [lab-12-s3-replication](lab-12-s3-replication/) |
| 13 | CloudFront CDN | CloudFront (OAC), S3 | [lab-13-cloudfront-cdn](lab-13-cloudfront-cdn/) |
| 13.5 | Global Accelerator | Global Accelerator, EC2 | [lab-13.5-global-accelerator](lab-13.5-global-accelerator/) |
| 14 | SQS Messaging | SQS | [lab-14-sqs](lab-14-sqs/) |
| 14.5 | SNS Fan-Out to SQS | SNS, SQS | [lab-14.5-sns-fanout](lab-14.5-sns-fanout/) |
| 15 | ECS Fargate: Deploy Nginx | ECS, Fargate | [lab-15-ecs-fargate](lab-15-ecs-fargate/) |
| 16 | Lambda + S3 Trigger + CloudWatch Debugging | Lambda, S3, CloudWatch Logs | [lab-16-lambda-s3-trigger](lab-16-lambda-s3-trigger/) |
| 17 | DynamoDB Table | DynamoDB | [lab-17-dynamodb](lab-17-dynamodb/) |

## Notes

- **All AWS resources were deleted after each lab.** Every lab ends with a cleanup section.
- Account IDs, resource IDs, IP addresses, ARNs and similar identifiers are replaced with placeholders such as `<ACCOUNT_ID>`, `<INSTANCE_ID>` or `<IP>`, and blurred in the screenshots ([`tools/redact.py`](tools/redact.py)).
- Most labs were done in the AWS Console in `eu-west-3` (Paris); Lab 02 uses the AWS CLI from Windows PowerShell.
