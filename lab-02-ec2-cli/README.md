# LAB 02 — IAM + EC2 from the AWS CLI

## Goal

Repeat the Lab 01 setup (IAM group, user, role, key pair, Security Group, EC2 with nginx) entirely from the AWS CLI in Windows PowerShell, then stop/start and terminate the instance and delete every resource.

A condensed copy-paste version of every command is in [COMMANDS.md](COMMANDS.md).

---

## A1 — Open AWS in the CLI

### Step 1 — Open terminal

On Windows:

```
PowerShell
```

---

### Step 2 — Check if AWS CLI is installed

```
aws --version
```

Expected result:

```
aws-cli/2...
```

This means AWS CLI is installed.
![lab02 a1 01](images/lab02-a1-01.png)

---

### Step 3 — Check current AWS identity

```
aws sts get-caller-identity
```

Expected result:

```
{
  "UserId": "...",
  "Account": "...",
  "Arn": "arn:aws:iam::<ACCOUNT_ID>:user/<IAM_USER>"
}
```

This confirms that my terminal is connected to my AWS account.

Important:

```
I should use my IAM admin user, not the root account.
```
![lab02 a1 02](images/lab02-a1-02.png)

----------------------------

### Step 4 — Check if AWS CLI is already configured

To check the current AWS CLI configuration:

```
aws configure list
```

This shows the current access key, secret key status, region and output format.

Expected result:

```
Name                    Value             Type    Location
----                    -----             ----    --------
access_key              ****************  shared-credentials-file
secret_key              ****************  shared-credentials-file
region                  eu-west-3         config-file
```

If the region is already set to:

```
eu-west-3
```

and `aws sts get-caller-identity` works, then AWS CLI is already configured.

If AWS CLI is not configured yet, run:

```
aws configure
```

Then enter:

```
AWS Access Key ID: <ACCESS_KEY_ID>
AWS Secret Access Key: <SECRET_ACCESS_KEY>
Default region name: eu-west-3
Default output format: json
```

Region used for this lab:

```
eu-west-3
```

This is the Paris AWS region.
![lab02 a1 03](images/lab02-a1-03.png)
---

### Step 5 — Test EC2 access

```
aws ec2 describe-instances --region eu-west-3
```

Expected result:

```
AWS returns JSON with EC2 instance information.
If there are no running instances, the list can be empty.
```
![lab02 a1 04](images/lab02-a1-04.png)
---

AWS Console = browser access to AWS
AWS CLI = terminal access to AWS
aws sts get-caller-identity = check who I am in AWS
aws configure list = check local AWS CLI configuration

---

## A2 — Create IAM group

### Goal

Create an IAM group from the terminal and attach a read-only permission policy to it.

This repeats the same IAM group setup from the AWS Console, but using AWS CLI.

---

### Step 1 — Create IAM group

```bash
aws iam create-group --group-name LabCLIReadOnlyGroup
```

Expected result:

```txt
AWS returns JSON with the new IAM group details.
```

![lab02 a2 01](images/lab02-a2-01.png)

---

### Step 2 — Attach ReadOnlyAccess policy

```bash
aws iam attach-group-policy \
  --group-name LabCLIReadOnlyGroup \
  --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

Expected result:

```txt
No output means the policy was attached successfully.
```
![lab02 a2 02](images/lab02-a2-02.png)

---

### Step 3 — Verify the group

```bash
aws iam get-group --group-name LabCLIReadOnlyGroup
```

Expected result:

```txt
AWS returns the IAM group information.
The group exists and can now be used for read-only users.
```

![lab02 a2 03](images/lab02-a2-03.png)

---

#### Step 4 - Verify in console

```
AWS Console → IAM → User groups → LabCLIReadOnlyGroup
```

Check:

```
Permissions → ReadOnlyAccess
```

![lab02 a2 04](images/lab02-a2-04.png)

### Notes

```txt
IAM Group = a place to manage permissions for multiple IAM users.
ReadOnlyAccess = permission policy that allows viewing AWS resources, but not changing them.
```

**PowerShell note:**
**Do not use \ for multi-line AWS CLI commands.**
**For Windows PowerShell, paste commands as one line.**

---

## A3 — Create IAM user

### Goal

Create an IAM user from the terminal and add it to the read-only IAM group.

This repeats the same IAM user setup from the AWS Console, but using AWS CLI.

---

### Step 1 — Create IAM user

```
aws iam create-user --user-name lab-cli-readonly-user
```

Expected result:

```
AWS returns JSON with the new IAM user details.
```

![lab02 a3 01](images/lab02-a3-01.png)

---

### Step 2 — Add user to IAM group

```
aws iam add-user-to-group --user-name lab-cli-readonly-user --group-name LabCLIReadOnlyGroup
```

Expected result:

```
No output means the user was added to the group successfully.
```
![lab02 a3 02](images/lab02-a3-02.png)

### Step 3 — Verify the user is in the group

```
aws iam get-group --group-name LabCLIReadOnlyGroup
```

Expected result:

```
AWS returns the IAM group information.
In the Users section, I should see lab-cli-readonly-user.
```

![lab02 a3 03](images/lab02-a3-03.png)

---

### Notes

```
IAM User = an identity for a person or application.
IAM Group = a place to manage permissions for multiple users.
This user gets ReadOnlyAccess because it belongs to LabCLIReadOnlyGroup.
```

---

## A4 — Create IAM role for EC2

### Goal

Create an IAM role that can be attached to an EC2 instance.

This role gives the EC2 instance permission to read from S3.

---

### Step 1 — Create trust policy file

In PowerShell, run:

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

#### Check if file exists

```
dir trust-policy-ec2.json
```

Expected result:

```txt
A file named trust-policy-ec2.json is created in the current folder.
```

![lab02 a4 01](images/lab02-a4-01.png)

---

### Step 2 — Create IAM role

```powershell
aws iam create-role --role-name LabCLIEC2S3ReadOnlyRole --assume-role-policy-document file://trust-policy-ec2.json
```

Expected result:

```txt
AWS returns JSON with the new IAM role details.
```

![lab02 a4 02](images/lab02-a4-02.png)

---

### Step 3 — Attach S3 read-only policy to the role

```powershell
aws iam attach-role-policy --role-name LabCLIEC2S3ReadOnlyRole --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

Expected result:

```txt
No output means the policy was attached successfully.
```

*Check it with:

```
aws iam list-attached-role-policies --role-name LabCLIEC2S3ReadOnlyRole
```

![lab02 a4 03](images/lab02-a4-03.png)

---

### Step 4 — Create instance profile and add role to it

```powershell
aws iam create-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

```powershell
aws iam add-role-to-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile --role-name LabCLIEC2S3ReadOnlyRole
```

Expected result:

```txt
The instance profile is created and the EC2 role is added to it.
This instance profile can later be attached to an EC2 instance.
```

![lab02 a4 04](images/lab02-a4-04.png)

---

### Verify

```powershell
aws iam get-role --role-name LabCLIEC2S3ReadOnlyRole
```

```powershell
aws iam get-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

Expected result:

```txt
AWS returns the role and instance profile information.
The instance profile should contain the role LabCLIEC2S3ReadOnlyRole.
```
![lab02 a4 05](images/lab02-a4-05.png)

---

### Notes

```txt
IAM role = permissions for an AWS service, for example EC2.
Trust policy = says who can use the role.
Permission policy = says what the role can do.
Instance profile = container that lets EC2 use the IAM role.
```

When using the AWS Console, attaching an IAM role to EC2 looks simple because AWS handles the instance profile in the background.

**When using AWS CLI, I need to create the instance profile separately and add the role to it.**

EC2 does not attach the role directly.
EC2 attaches an instance profile that contains the role.

---

## A5 — Create EC2 key pair

### Goal

Create a key pair from the terminal.

The key pair will be used later to connect to the EC2 instance with SSH.

---

### Step 1 — Create key pair and save `.pem` file

```powershell
aws ec2 create-key-pair --region eu-west-3 --key-name <KEY_PAIR_NAME> --query "KeyMaterial" --output text | Out-File -Encoding ascii <KEY_PAIR_NAME>.pem
```

Expected result:

```txt
A file named <KEY_PAIR_NAME>.pem is created in the current folder.
```

---

### Step 2 — Verify key pair exists in AWS

```powershell
aws ec2 describe-key-pairs --region eu-west-3 --key-names <KEY_PAIR_NAME>
```

Expected result:

```txt
AWS returns information about the key pair named <KEY_PAIR_NAME>.
```

![lab02 a5 01](images/lab02-a5-01.png)

---

### Step 3 — Security note

```txt
The .pem file is private.
Do not upload it to GitHub.
Do not share it.
Do not put it in public notes.
```

---

### Notes

```txt
Key pair = SSH login key for EC2.
AWS stores the public part.
I keep the private .pem file on my computer.
```

---

## A6 — Create Security Group

### Goal

Create a Security Group from the terminal.

This Security Group will allow:

- SSH on port 22 from my IP

- HTTP on port 80 from anywhere

---

### Step 1 — Get default VPC ID

```powershell
$VPC_ID = aws ec2 describe-vpcs --region eu-west-3 --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text
```

Check it:

```powershell
echo $VPC_ID
```

Expected result:

```txt
vpc-...
```

![lab02 a6 01](images/lab02-a6-01.png)

---

### Step 2 — Get my public IP

```powershell
$MY_IP = (Invoke-RestMethod -Uri "https://checkip.amazonaws.com").Trim() + "/32"
```

Check it:

```powershell
echo $MY_IP
```

Expected result:

```txt
YOUR_PUBLIC_IP/32
```

![lab02 a6 02](images/lab02-a6-02.png)

---

### Step 3 — Create Security Group

```powershell
$SG_ID = aws ec2 create-security-group --region eu-west-3 --group-name lab-02-cli-sg --description "SSH and HTTP for CLI EC2 lab" --vpc-id $VPC_ID --query "GroupId" --output text
```

Check it:

```powershell
echo $SG_ID
```

Expected result:

```txt
sg-...
```

![lab02 a6 03](images/lab02-a6-03.png)

---

### Step 4 — Add inbound rules

Allow SSH from my IP:

```powershell
aws ec2 authorize-security-group-ingress --region eu-west-3 --group-id $SG_ID --protocol tcp --port 22 --cidr $MY_IP
```

![lab02 a6 04](images/lab02-a6-04.png)

Allow HTTP from anywhere:

```powershell
aws ec2 authorize-security-group-ingress --region eu-west-3 --group-id $SG_ID --protocol tcp --port 80 --cidr 0.0.0.0/0
```

![lab02 a6 05](images/lab02-a6-05.png)

Expected result:

```txt
AWS returns rule information or no error.
```

---

### Step 5 — Verify Security Group

```powershell
aws ec2 describe-security-groups --region eu-west-3 --group-ids $SG_ID
```

Expected result:

```txt
The Security Group should have:
SSH 22 from my IP
HTTP 80 from 0.0.0.0/0
```

![lab02 a6 06](images/lab02-a6-06.png)

---

### Notes

```txt
Security Group = firewall for EC2.

Inbound rules:
SSH 22 = login to the server
HTTP 80 = website access in browser

For SSH, use my IP when connecting from my own terminal.
Do not leave SSH open to 0.0.0.0/0 unless it is only a temporary test.
```

 In the **Console**, VPC is usually hidden/simplified because AWS selects your **default VPC** automatically.

In CLI, you must be more explicit.

```
VPC = private network space where EC2 and Security Groups live
```

Security Groups belong to a specific VPC, so when creating one from CLI, AWS needs to know:

```
Create this Security Group inside which VPC?
```

---

## A7 — Launch EC2 with User Data

### Goal

Launch an EC2 instance from the terminal.

This instance will use:

- Amazon Linux 2023

- Security Group created from CLI

- Key pair created from CLI

- IAM instance profile created from CLI

- User Data script to install nginx automatically

---

### Step 1 — Create User Data script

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

Expected result:

```txt
A file named user-data.sh is created in the current folder.
```

In PowerShell, check if the file exists:

```
dir user-data.sh
```

If it exists, you’ll see the file listed.

To check the content:

```
Get-Content user-data.sh
```

![lab02 a7 01](images/lab02-a7-01.png)

---

### Step 2 — Get Amazon Linux 2023 AMI ID

```powershell
$AMI_ID = aws ssm get-parameter --region eu-west-3 --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query "Parameter.Value" --output text
```

Check it:

```powershell
echo $AMI_ID
```

Expected result:

```txt
ami-...
```

![lab02 a7 02](images/lab02-a7-02.png)

---

### Step 3 — Get default subnet ID

```powershell
$SUBNET_ID = aws ec2 describe-subnets --region eu-west-3 --filters "Name=vpc-id,Values=$VPC_ID" --query "Subnets[0].SubnetId" --output text
```

Check it:

```powershell
echo $SUBNET_ID
```

Expected result:

```txt
subnet-...
```

![lab02 a7 03](images/lab02-a7-03.png)

---

### Step 4 — Launch EC2 instance

```powershell
$INSTANCE_ID = aws ec2 run-instances --region eu-west-3 --image-id $AMI_ID --instance-type t3.micro --key-name <KEY_PAIR_NAME> --iam-instance-profile Name=LabCLIEC2S3ReadOnlyProfile --user-data file://user-data.sh --subnet-id $SUBNET_ID --security-group-ids $SG_ID --associate-public-ip-address --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=lab02-cli}]" --query "Instances[0].InstanceId" --output text
```

Check it:

```powershell
echo $INSTANCE_ID
```

Expected result:

```txt
i-...
```

If there is an IAM instance profile error, wait 1 minute and run the command again.

![lab02 a7 04](images/lab02-a7-04.png)

---

### Step 5 — Wait until instance is running

```powershell
aws ec2 wait instance-running --region eu-west-3 --instance-ids $INSTANCE_ID
```

Expected result:

```txt
No output means AWS finished waiting and the instance is running.
```

To verify it, run:

```
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[].Instances[].State.Name' --output text
```

Expected result:

```
running
```

![lab02 a7 05](images/lab02-a7-05.png)

---

### Step 6 — Get public IP

```powershell
$PUBLIC_IP = aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query "Reservations[0].Instances[0].PublicIpAddress" --output text
```

Check it:

```powershell
echo $PUBLIC_IP
```

Expected result:

```txt
Public IPv4 address of the EC2 instance.
```

![lab02 a7 06](images/lab02-a7-06.png)

---

### Step 7 — Open website

```powershell
Start-Process "http://$PUBLIC_IP"
```

Expected result:

```txt
The browser opens the nginx page created by User Data.
```

![lab02 a7 07](images/lab02-a7-07.png)

![lab02 a7 08](images/lab02-a7-08.png)

---

### Notes

```txt
User Data = script that runs automatically when EC2 starts for the first time.

In this lab, User Data installs nginx automatically.
I do not need to connect to the instance and install nginx manually.
```

---

## A8 — Stop and start EC2

### Goal

Practice stopping and starting an existing EC2 instance from the terminal.

This is useful when I want to pause an instance and continue working later instead of terminating it.

---

### Step 1 — Stop the instance

```powershell
aws ec2 stop-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

![lab02 a8 01](images/lab02-a8-01.png)

Wait until stopped:

```powershell
aws ec2 wait instance-stopped --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

Expected result:

```txt
stopped
```

![lab02 a8 02](images/lab02-a8-02.png)

---

### Step 2 — Start the instance again

```powershell
aws ec2 start-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

![lab02 a8 03](images/lab02-a8-03.png)

Wait until running:

```powershell
aws ec2 wait instance-running --region eu-west-3 --instance-ids $INSTANCE_ID
```

Verify:

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

Expected result:

```txt
running
```

![lab02 a8 04](images/lab02-a8-04.png)

---

### Step 3 — Get the new public IP

After stopping and starting, the public IP can change.

```powershell
$PUBLIC_IP = aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].PublicIpAddress' --output text
```

Check it:

```powershell
echo $PUBLIC_IP
```

Open website again:

```powershell
Start-Process "http://$PUBLIC_IP"
```

Expected result:

```txt
The nginx page opens again in the browser.
```

---

### Notes

```txt
Stop instance = pause the server.
Start instance = run the server again.
Terminate instance = delete the server.

After stop/start, the public IP address can change.
EBS disk stays attached, so files and installed nginx should still be there.
```

---

## A9 — Terminate EC2 and clean up

### Goal

Permanently delete the EC2 instance created during the lab.

Terminate = delete the server.

---

### Step 1 — Terminate the instance

```powershell
aws ec2 terminate-instances --region eu-west-3 --instance-ids $INSTANCE_ID
```

Expected result:

```txt
AWS returns information about the instance shutting down.
```
![lab02 a9 01](images/lab02-a9-01.png)

---

### Step 2 — Wait until terminated

```powershell
aws ec2 wait instance-terminated --region eu-west-3 --instance-ids $INSTANCE_ID
```

Expected result:

```txt
No output means AWS finished waiting and the instance is terminated.
```

---

### Step 3 — Verify instance state

```powershell
aws ec2 describe-instances --region eu-west-3 --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].State.Name' --output text
```

Expected result:

```txt
terminated
```

![lab02 a9 02](images/lab02-a9-02.png)

---

### Notes

```txt
Terminate = permanently delete the EC2 instance.

After termination, I cannot start the same instance again.
For lab cleanup, terminate the instance when I no longer need it.
```

### Delete lab resources

Delete Security Group:

```
aws ec2 delete-security-group --region eu-west-3 --group-id $SG_ID
```

Delete key pair from AWS:

```
aws ec2 delete-key-pair --region eu-west-3 --key-name <KEY_PAIR_NAME>
```

Optional: delete local `.pem` file:

```
Remove-Item .\<KEY_PAIR_NAME>.pem
```

Remove user from group:

```
aws iam remove-user-from-group --user-name lab-cli-readonly-user --group-name LabCLIReadOnlyGroup
```

Delete IAM user:

```
aws iam delete-user --user-name lab-cli-readonly-user
```

Detach group policy:

```
aws iam detach-group-policy --group-name LabCLIReadOnlyGroup --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

Delete IAM group:

```
aws iam delete-group --group-name LabCLIReadOnlyGroup
```

Remove role from instance profile:

```
aws iam remove-role-from-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile --role-name LabCLIEC2S3ReadOnlyRole
```

Delete instance profile:

```
aws iam delete-instance-profile --instance-profile-name LabCLIEC2S3ReadOnlyProfile
```

Detach role policy:

```
aws iam detach-role-policy --role-name LabCLIEC2S3ReadOnlyRole --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

Delete IAM role:

```
aws iam delete-role --role-name LabCLIEC2S3ReadOnlyRole
```
