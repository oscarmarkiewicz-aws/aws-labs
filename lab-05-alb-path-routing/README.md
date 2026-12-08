# LAB 05 — ALB + Target Group + Listener Rules

## Goal

Create an Application Load Balancer with two EC2 instances behind it, set up a Target Group, and configure Listener Rules for path-based routing.

```
ALB receives traffic → checks listener rules → forwards to correct target group → EC2 handles request
```

---

## Part 1 — Create Security Group for ALB

### What I did

Created a security group for the ALB that accepts HTTP traffic from the internet.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab05-alb-sg`|
|Description|`Allow HTTP from internet`|
|VPC|default VPC|

Inbound rules:

|Type|Protocol|Port|Source|
|---|---|---|---|
|HTTP|TCP|80|`0.0.0.0/0`|

→ **Create security group**

### Screenshot
![lab05 alb sg](images/lab05-alb-sg.png)

### Notes

Create ALB SG first so you can reference it as source in the EC2 SG straight away — no need to edit later. ALB accepts HTTP from anywhere — it's the public entry point.

---

## Part 2 — Create Security Group for EC2 instances

### What I did

Created a security group for EC2 instances that only allows HTTP traffic from the ALB.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab05-ec2-sg`|
|Description|`Allow HTTP from ALB only`|
|VPC|default VPC|

Inbound rules:

|Type|Protocol|Port|Source|
|---|---|---|---|
|HTTP|TCP|80|Custom → `lab05-alb-sg`|
|SSH|TCP|22|`0.0.0.0/0`|

→ **Create security group**

### Screenshot

![lab05 ec2 sg](images/lab05-ec2-sg.png)

### Notes

We create ALB SG first so we can reference it as source here straight away — no need to edit later. Instances only accept HTTP from the ALB — not directly from the internet.

---
### Part 3 — Launch two EC2 instances

#### What I did

Launched two EC2 instances in different Availability Zones with the same User Data script. Each instance automatically displays its own Instance ID using the AWS Metadata Service (IMDSv2).

#### Instance 1

EC2 → **Launch instance**

|Field|Value|
|---|---|
|Name|`lab05-web-1`|
|AMI|Amazon Linux 2023|
|Instance type|t3.micro|
|Key pair|existing key pair|
|Subnet|eu-west-3a|
|Security group|`lab05-ec2-sg`|

#### Instance 2

|Field|Value|
|---|---|
|Name|`lab05-web-2`|
|AMI|Amazon Linux 2023|
|Instance type|t3.micro|
|Key pair|existing key pair|
|Subnet|eu-west-3b|
|Security group|`lab05-ec2-sg`|

User data (same for both instances):

bash

```bash
#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl start nginx
systemctl enable nginx
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
INSTANCE_ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
echo "<h1>Hello from $INSTANCE_ID</h1>" > /usr/share/nginx/html/index.html
mkdir -p /usr/share/nginx/html/images
echo "<h1>Images - $INSTANCE_ID</h1>" > /usr/share/nginx/html/images/index.html
```

→ **Launch instance** (do this twice)

#### Screenshot

![lab05 ec2s created](images/lab05-ec2s-created.png)

#### Notes

Different AZs (eu-west-3a and eu-west-3b) ensure High Availability — if one AZ goes down the ALB still routes traffic to the other.
Amazon Linux 2023 uses IMDSv2 by default which requires a token before fetching metadata. The TOKEN variable handles this — without it the Instance ID would be empty.
We create `/images/` path to test path-based routing in Part 8.

__________

## Part 4 — Create Target Group

### What I did

Created a Target Group and registered both EC2 instances.

### Click by click

EC2 → **Target Groups** → **Create target group**

|Field|Value|
|---|---|
|Target type|Instances|
|Name|`lab05-tg`|
|Protocol|HTTP|
|Port|80|
|VPC|default VPC|
|Health check path|`/`|

→ **Next**

Register targets:

- Check `lab05-web-1`
- Check `lab05-web-2`
- Click **Include as pending below**

→ **Create target group**

### Screenshot
![lab05 target group](images/lab05-target-group.png)

### Notes

Target type Instances = ALB routes to EC2 instances directly. Health check path / = ALB pings each instance on port 80 at / every 30s — if it gets 200 OK the instance is healthy. Unused status is normal before ALB is attached — targets become Healthy after ALB association. Register both instances before creating the ALB — saves time.

---

## Part 5 — Create Application Load Balancer

### What I did

Created an internet-facing ALB with a listener on port 80 forwarding to the target group.

### Click by click

EC2 → **Load Balancers** → **Create load balancer** → **Application Load Balancer**

|Field|Value|
|---|---|
|Name|`lab05-alb`|
|Scheme|Internet-facing|
|IP address type|IPv4|

Network mapping:

- VPC: default VPC
- Select at least 2 AZs

Security groups:

- Remove default SG
- Add `lab05-alb-sg`

Listener:

|Protocol|Port|Default action|
|---|---|---|
|HTTP|80|Forward to `lab05-tg`|

→ **Create load balancer**

### Screenshot

![lab05 alb created](images/lab05-alb-created.png)
### Notes

Wait 2-3 minutes for targets to pass health checks before testing. ALB DNS name is used to access the load balancer — not a public IP.

---

## Part 6 — Test the ALB

### What I did

Copied the ALB DNS name and tested that traffic is distributed between both instances.

### Click by click

EC2 → Load Balancers → select `lab05-alb` → copy **DNS name**

Open in browser:

```
http://<ALB-DNS-NAME>
```

Refresh several times — should alternate between:

```
Hello from Instance ID 1 (# <INSTANCE_ID>)
Hello from Instance ID 2 (# <INSTANCE_ID>)
```

### Screenshot
![lab05 test server1](images/lab05-test-server1.png)

![lab05 test server2](images/lab05-test-server2.png)

### Notes

ALB distributes requests round-robin between healthy instances. If one instance fails health check — ALB stops sending traffic to it automatically.

---

## Part 7 — Add Listener Rule for path-based routing

### What I did

Added a listener rule to route `/images/*` traffic to a separate target group.

### Click by click

First create a second target group for images:

EC2 → Target Groups → **Create target group**

|Field|Value|
|---|---|
|Name|`lab05-images-tg`|
|Protocol|HTTP|
|Port|80|
|Health check path|`/images/`|

Register both instances → **Create target group**

Then add the rule:

EC2 → Load Balancers → select `lab05-alb` → **Listeners and rules** tab → click on `HTTP:80` → **Add rule**

|Field|Value|
|---|---|
|Name|`images-rule`|
|Condition type|Path|
|Path pattern|`/images/*`|
|Action|Forward to `lab05-images-tg`|
|Priority|1|

→ **Create**

Test in browser:

```
http://<ALB-DNS-NAME>/images/
```

Should return:

```
Images - ID 1 (# <INSTANCE_ID>)
```

or

```
Images - ID 2 (# <INSTANCE_ID>)
```

### Screenshot

![lab05 listener rule](images/lab05-listener-rule.png)

![lab05 images path test](images/lab05-images-path-test.png)

### Notes

Rules are evaluated by priority — lower number = checked first. Default rule (forward to lab05-tg) catches everything that doesn't match any rule. This is how microservices routing works in real environments — /api → API servers, /static → static servers.

---

## Part 8 — Cleanup

### What I did

Removed all resources created in this lab.

### Click by click

1. EC2 → Load Balancers → delete `lab05-alb`
2. EC2 → Target Groups → delete `lab05-tg`
3. EC2 → Target Groups → delete `lab05-images-tg`
4. EC2 → Instances → terminate `lab05-web-1`
5. EC2 → Instances → terminate `lab05-web-2`
6. EC2 → Security Groups → delete `lab05-ec2-sg`
7. EC2 → Security Groups → delete `lab05-alb-sg`

> ⚠️ Delete Load Balancer before Target Groups. Delete Target Groups before Security Groups.

### Cleanup checklist

- [x] lab05-alb deleted
- [x] lab05-tg deleted
- [x] lab05-images-tg deleted
- [x] lab05-web-1 terminated
- [x] lab05-web-2 terminated
- [x] lab05-ec2-sg deleted
- [x] lab05-alb-sg deleted

---

## Summary

Built a full ALB setup: two EC2 instances behind a load balancer, traffic distributed evenly between them. Added path-based routing so `/images/*` goes to a dedicated target group. The EC2 instances are not directly accessible from the internet — only through the ALB.
