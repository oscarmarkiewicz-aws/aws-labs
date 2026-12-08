# LAB 06 — ALB + ASG + Launch Template + Scaling Policy

## Goal

Create an Auto Scaling Group with a Launch Template behind an Application Load Balancer. Configure a scaling policy that automatically adds or removes EC2 instances based on CPU load.

```
Internet → ALB → Target Group → ASG (min/desired/max EC2 instances)
                                     ↑
                              Scaling Policy (CPU > 50% → scale out)
```

---

## Part 1 — Create Security Group for ALB

### What I did

Created a security group for the ALB that accepts HTTP traffic from the internet.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab06-alb-sg`|
|Description|`Allow HTTP from internet`|
|VPC|default VPC|

Inbound rules:

|Type|Protocol|Port|Source|
|---|---|---|---|
|HTTP|TCP|80|`0.0.0.0/0`|

→ **Create security group**

### Screenshot

![lab06 p1 alb sg](images/lab06-p1-alb-sg.png)

### Notes

ALB SG created first so we can reference it as source in EC2 SG.

---

## Part 2 — Create Security Group for EC2 instances

### What I did

Created a security group for EC2 instances that only allows HTTP traffic from the ALB.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab06-ec2-sg`|
|Description|`Allow HTTP from ALB only`|
|VPC|default VPC|

Inbound rules:

|Type|Protocol|Port|Source|
|---|---|---|---|
|HTTP|TCP|80|Custom → `lab06-alb-sg`|
|SSH|TCP|22|`0.0.0.0/0`|

→ **Create security group**

### Screenshot

![lab06 p2 ec2 sg](images/lab06-p2-ec2-sg.png)

### Notes

EC2 instances are not directly accessible from the internet — only through the ALB.

---

## Part 3 — Create Launch Template

### What I did

Created a Launch Template that ASG will use to launch new EC2 instances. User Data installs nginx and displays the Instance ID on the page.

### Click by click

EC2 → **Launch Templates** → **Create launch template**

|Field|Value|
|---|---|
|Name|`lab06-lt`|
|Description|`Lab06 nginx web server`|
|AMI|Amazon Linux 2023 (latest)|
|Instance type|t3.micro|
|Key pair|existing key pair|
|Security group|`lab06-ec2-sg`|

User data:

```bash
#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl start nginx
systemctl enable nginx
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
INSTANCE_ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
echo "<h1>Hello from $INSTANCE_ID</h1>" > /usr/share/nginx/html/index.html
```

→ **Create launch template**

### Screenshot
![lab06 p3 launch template](images/lab06-p3-launch-template.png)

### Notes

Launch Template replaces Launch Configuration (legacy). ASG uses the template to launch identical instances automatically. IMDSv2 requires a token — the two-step curl handles this on Amazon Linux 2023.

---

## Part 4 — Create Target Group

### What I did

Created a Target Group for the ALB to forward traffic to ASG instances.

### Click by click

EC2 → **Target Groups** → **Create target group**

|Field|Value|
|---|---|
|Target type|Instances|
|Name|`lab06-tg`|
|Protocol|HTTP|
|Port|80|
|VPC|default VPC|
|Health check path|`/`|

→ **Next** → skip registering targets (ASG will do it automatically) → **Create target group**

### Screenshot

![lab06 p4 target group](images/lab06-p4-target-group.png)

### Notes

Do not register instances manually — ASG registers and deregisters them automatically as it scales.

---

## Part 5 — Create Application Load Balancer

### What I did

Created an internet-facing ALB with a listener on port 80 forwarding to the target group.

### Click by click

EC2 → **Load Balancers** → **Create load balancer** → **Application Load Balancer**

|Field|Value|
|---|---|
|Name|`lab06-alb`|
|Scheme|Internet-facing|
|IP address type|IPv4|

Network mapping:

- VPC: default VPC
- Select at least 2 AZs (eu-west-3a, eu-west-3b)

Security groups:

- Remove default SG
- Add `lab06-alb-sg`

Listener:

|Protocol|Port|Default action|
|---|---|---|
|HTTP|80|Forward to `lab06-tg`|

→ **Create load balancer**

### Screenshot

![lab06 p5 alb created](images/lab06-p5-alb-created.png)

### Notes

Copy the ALB DNS name — you will need it to test in the browser later.

---

## Part 6 — Create Auto Scaling Group

### What I did

Created an ASG using the Launch Template, attached it to the ALB Target Group, and set min/desired/max capacity.

### Click by click

EC2 → **Auto Scaling Groups** → **Create Auto Scaling group**

**Step 1 — Name and template:**

|Field|Value|
|---|---|
|Name|`lab06-asg`|
|Launch template|`lab06-lt`|

→ **Next**

**Step 2 — Network:**

|Field|Value|
|---|---|
|VPC|default VPC|
|Subnets|eu-west-3a, eu-west-3b|

→ **Next**

**Step 3 — Load balancing:**

|Field|Value|
|---|---|
|Attach to existing LB|Yes|
|Existing target groups|`lab06-tg`|
|Health check type|ELB|
|Health check grace period|300 seconds|

→ **Next**

**Step 4 — Capacity:**

|Field|Value|
|---|---|
|Minimum|1|
|Desired|2|
|Maximum|4|

→ **Next** → **Next** → **Create Auto Scaling group**

### Screenshot
![lab06 p6 asg created](images/lab06-p6-asg-created.png)

![lab06 p6 asg instances](images/lab06-p6-asg-instances.png)

### Notes

ELB health check is more reliable than EC2 health check when instances are behind a load balancer — it checks if the app responds, not just if the instance is running. Desired = 2 means ASG launches 2 instances immediately after creation.

---

## Part 7 — Test the ALB

### What I did

Verified that traffic is distributed between ASG instances via the ALB.

### Click by click

EC2 → Load Balancers → select `lab06-alb` → copy **DNS name**

Open in browser:

```
http://<ALB-DNS-NAME>
```

Refresh several times — should alternate between two different Instance IDs.

### Screenshot
![lab06 p7 test instances](images/lab06-p7-test-instances.png)

### Notes

Wait 2-3 minutes after ASG creation for instances to pass health checks before testing.

---

## Part 8 — Create Scaling Policy

### What I did

Created a Target Tracking scaling policy that automatically adds instances when average CPU exceeds 50%.

### Click by click

EC2 → Auto Scaling Groups → select `lab06-asg` → **Automatic scaling** tab → **Create dynamic scaling policy**

|Field|Value|
|---|---|
|Policy type|Target tracking scaling|
|Scaling policy name|`lab06-cpu-scaling`|
|Metric type|Average CPU utilization|
|Target value|50|
|Warm up|300 seconds|

→ **Create**

### Screenshot

![lab06 p8 scaling policy](images/lab06-p8-scaling-policy.png)

### Notes

Target tracking = AWS automatically creates CloudWatch alarms and adjusts capacity to keep CPU around 50%. Scale out happens faster than scale in — ASG waits before removing instances to avoid flapping.

---

## Part 9 — Cleanup

### What I did

Removed all resources created in this lab in the correct order.

### Click by click

1. EC2 → Auto Scaling Groups → select `lab06-asg` → **Delete**
2. EC2 → Load Balancers → delete `lab06-alb`
3. EC2 → Target Groups → delete `lab06-tg`
4. EC2 → Launch Templates → delete `lab06-lt`
5. EC2→ Instances → delete both instances
6. EC2 → Security Groups → delete `lab06-ec2-sg`
7. EC2 → Security Groups → delete `lab06-alb-sg`

> ⚠️ Delete ASG first — it will terminate all managed instances automatically. Then delete ALB before Target Group. Delete EC2 SG before ALB SG.

### Cleanup checklist

- [x] lab06-asg deleted (instances terminated automatically)
- [x] lab06-alb deleted
- [x] lab06-tg deleted
- [x] lab06-lt deleted
- [x] Terminate instances
- [x] lab06-ec2-sg deleted
- [x] lab06-alb-sg deleted

---

## Summary

Built a fully automated scaling setup: Launch Template defines the instance configuration, ASG manages the fleet (min 1 / desired 2 / max 4), ALB distributes traffic across all healthy instances. Target tracking scaling policy keeps CPU around 50% by adding or removing instances automatically. Instances are never exposed directly to the internet — all traffic goes through the ALB.
