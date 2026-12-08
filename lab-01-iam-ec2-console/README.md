# LAB 01 — IAM + EC2 Basic Web Server

## Goal

Create a basic AWS lab using IAM, Security Group and EC2.
Launch an Amazon Linux EC2 instance, connect to it, install nginx, test the website in the browser, and clean up resources.

---

## Part 1 — IAM mini setup

### What I did

I created:

- one IAM group with read-only permissions

- one IAM test user

- one IAM role for EC2

### Screenshot
![usergroupcreated](images/usergroupcreated.png)
![usercreated](images/usercreated.png)
![rolecreated](images/rolecreated.png)

## Notes

User = for a human.
Group = permissions for many users.
Role = permissions for AWS services, for example EC2.

## Click by click:
### 1. IAM group
IAM → User groups → Create group
→ Group name: `LabReadOnlyGroup`
→ Attach policy: `ReadOnlyAccess`
→ Create group
### 2. IAM user
IAM → Users → Create user
→ User name: `lab-readonly-user`
→ Add user to group
→ Select: `LabReadOnlyGroup`
→ Create user
### 3. IAM role for EC2
IAM → Roles → Create role
→ Trusted entity: `AWS service`
→ Use case: `EC2`
→ Attach policy: `AmazonS3ReadOnlyAccess`
→ Role name: `LabEC2S3ReadOnlyRole`
→ Create role

---

## Part 2 — Security Group

### What I did

I created a Security Group for the EC2 web server.

Inbound rules:

- SSH 22 from My IP

- HTTP 80 from Anywhere IPv4

Outbound rules:

- default outbound rule allowed

### Screenshot
![securitygroupcreated](images/securitygroupcreated.png)
### Notes

Security Group = firewall for EC2.
SSH 22 = server login.
HTTP 80 = website access in browser.

## Click by click:

EC2 → Security Groups → Create security group
→ Name: `lab01`
→ Description: `SSH and HTTP for EC2 lab`
→ VPC: default VPC

Inbound rules:
→ SSH → Port 22 → Source: `My IP`
→ HTTP → Port 80 → Source: `Anywhere IPv4`

→ Create security group

---

## Part 3 — EC2 instance

### What I did

I launched an EC2 instance with:

- Amazon Linux 2023

- t2.micro or t3.micro

- key pair for SSH access

- Security Group: lab01

- IAM role: Lab01-readonly

### Screenshot
![ec2instancecreated](images/ec2instancecreated.png)
### Notes

EC2 = virtual server.
AMI = operating system/template.
Instance type = server size.
Key pair = SSH login.
IAM role = what EC2 can do in AWS.  (**Advanced details --> IAM instance profile**)
Security Group = what network traffic can reach EC2.

## Click by click

EC2 → Instances → Launch instance
→ Name: `lab01`
→ AMI: `Amazon Linux 2023`
→ Instance type: `t3.micro` or `t2.micro`
→ Key pair: create/select `<KEY_PAIR_NAME>`
→ Security Group: select existing `lab01`
→ Storage: default `8 GiB gp3`
→ Advanced details → IAM role: `LabEC2S3ReadOnlyRole`
→ User Data: empty
→ Launch instance

Wait until:
→ Instance state: `Running`
→ Status checks: passed

---

## Part 4 — Connect to EC2

### What I did

I connected to the EC2 instance using EC2 Instance Connect.

### Screenshot
![ec2launched](images/ec2launched.png)
## Click by click

EC2 → Instances → select `lab01`
→ Connect
→ EC2 Instance Connect
→ Connect using Public IP
→ Username: `ec2-user`
→ Connect

If it fails:
→ Security Group → Inbound rules
→ temporarily change SSH 22 to `Anywhere IPv4`
 →Connect again

___________________________________________________________

## Part 5 — Install nginx

### Commands

```bash
sudo dnf update -y
sudo dnf install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
sudo systemctl status nginx
```

### Screenshot
![nginxinstalled](images/nginxinstalled.png)
### Notes

nginx is a simple web server used in this lab to test if EC2, Security Group, public IP and port 80 work correctly.

## Click by click

In EC2 terminal, run one by one:

```
sudo dnf update -y
sudo dnf install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
sudo systemctl status nginx
```

Check:

`Active: active (running)`

---

## Part 6 — Test in browser

### What I did

I copied the EC2 public IPv4 address and opened it in the browser:

```txt
http://<PUBLIC_IP>
```

### Screenshot

![nginxconfirmbrowser](images/nginxconfirmbrowser.png)
### Flow

Browser → Public IP → Security Group port 80 → EC2 → nginx

---

## Part 7 — Cleanup

### What I did

I terminated the EC2 instance after the lab to avoid unnecessary costs.

### Screenshot
![instanceterminated](images/instanceterminated.png)
![instanceterminationconfirmation](images/instanceterminationconfirmation.png)
![securitygroupdeleted](images/securitygroupdeleted.png)
![userdeleted](images/userdeleted.png)
![usergroupdeleted](images/usergroupdeleted.png)
![keypairdeleted](images/keypairdeleted.png)
### Cleanup checklist

- EC2 instance terminated
- Security group terminated
- Iam role deleted
- Iam user deleted
- key deleted
- .pem file deleted

- No unnecessary test resources left running

EC2 → Instances → select `lab01`
→ Instance state → Terminate instance
→ Confirm

Wait until: `Terminated`

Then delete lab resources:
EC2 → Security Groups → `lab01` → Delete
IAM → Users → `lab-readonly-user` → Delete
IAM → User groups → `LabReadOnlyGroup` → Delete
IAM → Roles → `LabEC2S3ReadOnlyRole` → Delete

Optional:
EC2 → Key pairs → `<KEY_PAIR_NAME>` → Delete

Final check:
EC2 Dashboard → Running instances = 0

---

## Summary

In this lab, I created a basic AWS setup with IAM, Security Group and EC2.
I connected to the instance, installed nginx, tested the public web page, and cleaned up the resources.

## Optional Part 8 — User Data bootstrap

After completing the manual setup, I repeated the EC2 launch with User Data.

This time I did not connect to the instance to install nginx manually.
Instead, nginx was installed automatically during the first boot using this User Data script:

```bash
#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl start nginx
systemctl enable nginx
echo "<h1>Hello from EC2 User Data Bootstrap</h1>" > /usr/share/nginx/html/index.html
```
