# LAB 02 — AWS CLI Command Library (PowerShell)

## 1. Open AWS in CLI

Check AWS CLI version:

```powershell
aws --version
```

Check current AWS identity:

```powershell
aws sts get-caller-identity
```

Check AWS CLI configuration:

```powershell
aws configure list
```

Configure AWS CLI if needed:

```powershell
aws configure
```

Test EC2 access:

```powershell
aws ec2 describe-instances --region eu-west-3
```

---

## 2. IAM group

Create IAM group:

```powershell
aws iam create-group --group-name LabCLIReadOnlyGroup
```

Attach ReadOnlyAccess policy:

```powershell
aws iam attach-group-policy --group-name LabCLIReadOnlyGroup --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

Verify attached group policy:

```powershell
aws iam list-attached-group-policies --group-name LabCLIReadOnlyGroup
```

Verify group:

```powershell
aws iam get-group --group-name LabCLIReadOnlyGroup
```

---

## 3. IAM user

Create IAM user:

```powershell
aws iam create-user --user-name lab-cli-readonly-user
```

Add user to group:

```powershell
aws iam add-user-to-group --user-name lab-cli-readonly-user --group-name LabCLIReadOnlyGroup
```

Verify user is in group:

```powershell
aws iam get-group --group-name LabCLIReadOnlyGroup
```

---

## 4. IAM role for EC2

Create trust policy file:

```powershell
@'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
'@ | Out-File -Encoding ascii trust-policy-ec2.json
```

Check trust policy file exists:

```powershell
dir trust-policy-ec2.json
```

Check trust policy content:

```powershell
Get-Content trust-policy-ec2.json
```

Create IAM role:

```powershell
aws iam create-role --role-name LabCLIEC2S3ReadOnlyRole --assume-role-policy-document file://trust-policy-ec2.json
```

Attach S3 read-only policy to role:

```powershell
aws iam attach-role-policy --role-name LabCLIEC2S3ReadOnlyRole --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

Verify attached role policy:

```powershell
aws iam list-attached-role-policies --role-name LabCLIEC2S3ReadOnlyRole
```

Create instance profile:

```powershell
aws iam create-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

Add role to instance profile:

```powershell
aws iam add-role-to-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile --role-name LabCLIEC2S3ReadOnlyRole
```

Verify role:

```powershell
aws iam get-role --role-name LabCLIEC2S3ReadOnlyRole
```

Verify instance profile:

```powershell
aws iam get-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

---

## 5. EC2 key pair

Create key pair and save `.pem` file:

```powershell
aws ec2 create-key-pair --region eu-west-3 --key-name <KEY_PAIR_NAME> --query "KeyMaterial" --output text | Out-File -Encoding ascii <KEY_PAIR_NAME>.pem
```

Verify key pair exists:

```powershell
aws ec2 describe-key-pairs --region eu-west-3 --key-names <KEY_PAIR_NAME>
```

---

## 6. Security Group

Get default VPC ID:

```powershell
$VPC_ID = aws ec2 describe-vpcs --region eu-west-3 --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text
```

Check VPC ID:

```powershell
echo $VPC_ID
```

Get my public IP:

```powershell
$MY_IP = (Invoke-RestMethod -Uri "https://checkip.amazonaws.com").Trim() + "/32"
```

Check my public IP:

```powershell
echo $MY_IP
```

Create Security Group:

```powershell
$SG_ID = aws ec2 create-security-group --region eu-west-3 --group-name lab-02-cli-sg --description "SSH and HTTP for CLI EC2 lab" --vpc-id $VPC_ID --query "GroupId" --output text
```

Check Security Group ID:

```powershell
echo $SG_ID
```

Allow SSH from my IP:

```powershell
aws ec2 authorize-security-group-ingress --region eu-west-3 --group-id $SG_ID --protocol tcp --port 22 --cidr $MY_IP
```

Allow HTTP from anywhere:

```powershell
aws ec2 authorize-security-group-ingress --region eu-west-3 --group-id $SG_ID --protocol tcp --port 80 --cidr 0.0.0.0/0
```

Verify Security Group:

```powershell
aws ec2 describe-security-groups --region eu-west-3 --group-ids $SG_ID
```

---

## 7. User Data

Create User Data script:

```powershell
@'
#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl start nginx
systemctl enable nginx
echo "<h1>Hello from EC2 CLI User Data</h1>" > /usr/share/nginx/html/index.html
'@ | Out-File -Encoding ascii user-data.sh
```

Check file exists:

```powershell
dir user-data.sh
```

Check file content:

```powershell
Get-Content user-data.sh
```

---

## 8. Launch EC2 instance

Get Amazon Linux 2023 AMI ID:

```powershell
$AMI_ID = aws ssm get-parameter --region eu-west-3 --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query "Parameter.Value" --output text
```

Check AMI ID:

```powershell
echo $AMI_ID
```

Fallback if needed:

```powershell
$AMI_ID = "<AMI_ID>"
```

Get default subnet ID:

```powershell
$SUBNET_ID = aws ec2 describe-subnets --region eu-west-3 --filters "Name=vpc-id,Values=$VPC_ID" --query "Subnets[0].SubnetId" --output text
```

Check subnet ID:

```powershell
echo $SUBNET_ID
```

Launch EC2 instance:

```powershell
$INSTANCE_ID = aws ec2 run-instances --region eu-west-3 --image-id $AMI_ID --instance-type t3.micro --key-name <KEY_PAIR_NAME> --iam-instance-profile Name=LabCLIEC2S3ReadOnlyProfile --user-data file://user-data.sh --subnet-id $SUBNET_ID --security-group-ids $SG_ID --associate-public-ip-address --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=lab02-cli}]" --query "Instances[0].InstanceId" --output text
```

Check instance ID:

```powershell
echo $INSTANCE_ID
```

Wait until instance is running:

```powershell
aws ec2 wait instance-running --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify instance state:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

---

## 9. Get public IP and open website

Get public IP:

```powershell
$PUBLIC_IP = aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].PublicIpAddress' --output text
```

Check public IP:

```powershell
echo $PUBLIC_IP
```

Open website:

```powershell
Start-Process "http://$PUBLIC_IP"
```

---

## 10. Stop and start instance

Stop instance:

```powershell
aws ec2 stop-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

Wait until stopped:

```powershell
aws ec2 wait instance-stopped --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify stopped state:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

Start instance:

```powershell
aws ec2 start-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

Wait until running:

```powershell
aws ec2 wait instance-running --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify running state:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

Get public IP again:

```powershell
$PUBLIC_IP = aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].PublicIpAddress' --output text
```

Open website again:

```powershell
Start-Process "http://$PUBLIC_IP"
```

---

## 11. Terminate instance

Terminate EC2 instance:

```powershell
aws ec2 terminate-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

Wait until terminated:

```powershell
aws ec2 wait instance-terminated --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify terminated state:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

---

## 12. Delete lab resources

Delete Security Group:

```powershell
aws ec2 delete-security-group --region eu-west-3 --group-id $SG_ID
```

Delete key pair from AWS:

```powershell
aws ec2 delete-key-pair --region eu-west-3 --key-name <KEY_PAIR_NAME>
```

Optional: delete local `.pem` file:

```powershell
Remove-Item .\<KEY_PAIR_NAME>.pem
```

Remove user from group:

```powershell
aws iam remove-user-from-group --user-name lab-cli-readonly-user --group-name LabCLIReadOnlyGroup
```

Delete IAM user:

```powershell
aws iam delete-user --user-name lab-cli-readonly-user
```

Detach group policy:

```powershell
aws iam detach-group-policy --group-name LabCLIReadOnlyGroup --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

Delete IAM group:

```powershell
aws iam delete-group --group-name LabCLIReadOnlyGroup
```

Remove role from instance profile:

```powershell
aws iam remove-role-from-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile --role-name LabCLIEC2S3ReadOnlyRole
```

Delete instance profile:

```powershell
aws iam delete-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

Detach role policy:

```powershell
aws iam detach-role-policy --role-name LabCLIEC2S3ReadOnlyRole --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

Delete IAM role:

```powershell
aws iam delete-role --role-name LabCLIEC2S3ReadOnlyRole
```

---

## PowerShell notes

Use one-line AWS CLI commands in PowerShell.

For AWS CLI `--query`, use single quotes:

```powershell
--query 'Reservations[0].Instances[0].State.Name'
```

Do not use Linux-style line breaks with `\` in PowerShell.

---

## Security notes

Never publish:

```txt
Access Key ID
Secret Access Key
.pem files
AWS account ID
public/private keys
```
