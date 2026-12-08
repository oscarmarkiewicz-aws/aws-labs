# LAB 09 — Route 53: Routing Policies + Domain + Hosted Website

## Goal

Register a domain in Route 53, launch EC2 instances in different AZs, put an ALB in front of them, point your domain to the ALB and test routing policies.

```
Browser → your-domain.com → Route 53 → ALB (eu-west-1) → EC2 instances (eu-west-1 / us-east-1 / ap-southeast-1)
```

---

## Part 1 — Register a Domain

### What I did

Registered a domain directly in Route 53.

### Click by click

AWS Console → search **Route 53** → **Domains** → **Register domains**

| Field | Value |
| ----- | ----- |
| Domain name | search for available domain (e.g. `yourdomain.com`) |
| Duration | 1 year |
| Auto-renew | Disable |

→ Add to cart → **Proceed to checkout** → fill in contact details → **Submit**

Wait for confirmation email — can take a few minutes to 24 hours.

### Notes

Cheapest domains are `.click`, `.link` or `.info` (~$3-5/year). Route 53 automatically creates a Public Hosted Zone after registration.

---

## Part 2 — Verify Hosted Zone and Install DNS Tools on EC2

### What I did

Confirmed that Route 53 created a Hosted Zone for the domain, noted the NS records, and installed DNS lookup tools on a temporary EC2 to test records from inside AWS.

### Click by click

**Check Hosted Zone:**

Route 53 → **Hosted zones** → confirm your domain appears → click it → note the 4 NS records

**Launch a test EC2 (temporary, for terminal testing):**

EC2 → **Launch instance**

| Field          | Value                                                                               |
| -------------- | ----------------------------------------------------------------------------------- |
| Name           | `lab09-test-ec2`                                                                    |
| AMI            | Amazon Linux 2023                                                                   |
| Instance type  | t3.micro                                                                            |
| Security group | Create new → allow SSH from My IP (for lab to connect i also add inbound 0.0.0.0/0) |

Launch the instance with this User data — it installs DNS tools (dig, nslookup) and nginx serving a page with the instance's AZ:

```bash
#!/bin/bash
dnf update -y
dnf install -y bind-utils nginx
systemctl start nginx
systemctl enable nginx
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
AZ=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/placement/availability-zone)
echo "<h1>Hello from $AZ</h1>" > /usr/share/nginx/html/index.html
```

Connect via EC2 Instance Connect, then verify the tools:

```bash
dig -v
nslookup -version
```

### Screenshot

![lab09 p2 hosted zone](images/lab09-p2-hosted-zone.png)

![lab09 p2 tools installed](images/lab09-p2-tools-installed.png)

### Notes

`dig` and `nslookup` let you query DNS records from the terminal. We will use them throughout the lab to verify records are working.
EC2 Instance Connect (browser) connects from AWS IP ranges, NOT from your IP — "My IP" alone as SSH source will block it. For labs, add SSH 22 from 0.0.0.0/0. HTTP 80 is needed to test nginx responses when checking routing policies.

---

## Part 3 — Launch EC2 Web Instances

### What I did

Launched 3 EC2 instances in different AWS Regions. Each displays its Instance ID and AZ on the nginx homepage.

### Click by click

EC2 → **Launch instance**

**Instance 1:**

| Field | Value |
| ----- | ----- |
| Name | `lab09-web-1` |
| AMI | Amazon Linux 2023 |
| Instance type | t3.micro |
| Region | eu-west-1 (Ireland) |
| Security group | Create new → `lab09-ec2-sg` |

Inbound rules for `lab09-ec2-sg`:

| Type | Protocol | Port | Source |
| ---- | -------- | ---- | ------ |
| HTTP | TCP | 80 | `0.0.0.0/0` (we will restrict to ALB SG after creating ALB) |

User data:

```bash
#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl start nginx
systemctl enable nginx
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
INSTANCE_ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
AZ=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/placement/availability-zone)
echo "<h1>Hello from $INSTANCE_ID in $AZ</h1>" > /usr/share/nginx/html/index.html
```

→ **Launch instance**

**Instance 2:** same as above but Name = `lab09-web-2`, Region = `us-east-1` (Virginia), Security group = create new `lab09-ec2-sg` in that region

**Instance 3:** same as above but Name = `lab09-web-3`, Region = `ap-southeast-1` (Singapore), Security group = create new `lab09-ec2-sg` in that region

### Screenshot

![lab09 p3 instances running](images/lab09-p3-instances-running.png)

### Notes

User data uses IMDSv2 (two-step curl with token) — required on Amazon Linux 2023. Each page shows AZ and region so you can see which instance responds when testing routing. Remember to switch to the correct region in AWS Console when launching each instance.

---

## Part 4 — Create Target Group and ALB

### What I did

Created a Target Group with only `lab09-web-1` (eu-west-1), then an ALB in eu-west-1. The other two instances exist but are not registered — this is demonstrated in Part 5.

### Click by click

**Target Group:**

EC2 → **Target Groups** → **Create target group**

| Field | Value |
| ----- | ----- |
| Target type | Instances |
| Name | `lab09-tg` |
| Protocol | HTTP / Port 80 |
| VPC | default VPC |
| Health check path | `/` |

Register targets: select only `lab09-web-1` → **Include as pending below** → **Create target group**

**ALB Security Group:**

EC2 → Security Groups → **Create security group**

| Field | Value |
| ----- | ----- |
| Name | `lab09-alb-sg` |
| Description | `Allow HTTP from internet` |
| VPC | default VPC |

Inbound rules:

| Type | Protocol | Port | Source |
| ---- | -------- | ---- | ------ |
| HTTP | TCP | 80 | `0.0.0.0/0` |

→ **Create security group**

**Restrict EC2 SG to ALB only:**

EC2 → Security Groups → `lab09-ec2-sg` → **Edit inbound rules** → change Source from `0.0.0.0/0` to `lab09-alb-sg` → **Save**

**ALB:**

EC2 → **Load Balancers** → **Create load balancer** → **Application Load Balancer**

| Field                     | Value                           |
| ------------------------- | ------------------------------- |
| Name                      | `lab09-alb`                     |
| Scheme                    | Internet-facing                 |
| AZs                       | select all AZs in eu-west-1     |
| Security group            | `lab09-alb-sg` (remove default) |
| Listener (Routing action) | target group - lab09-tg         |

→ **Create load balancer**

Wait until `lab09-web-1` shows **Healthy** in Target Groups.

### Screenshot

![lab09 p4 alb created](images/lab09-p4-alb-created.png)

![lab09 p4 sg restricted](images/lab09-p4-sg-restricted.png)
![lab09 p4 alb created 1](images/lab09-p4-alb-created-1.png)

![lab09 p4 targets healthy](images/lab09-p4-targets-healthy.png)

---

## Part 5 — Verify Instances Directly and Test ALB with One Target

### What I did

First verified each EC2 instance directly by its public IP. Then tested the ALB DNS and confirmed it only returns the single registered instance — lab09-web-1.

### Click by click

**Check each EC2 directly by public IP:**

EC2 → Instances → copy Public IPv4 of each instance → open in browser:

```
http://<IP-of-lab09-web-1> → TIMEOUT (expected — SG allows HTTP only from ALB)
http://<IP-of-lab09-web-2>   → Hello from i-xxxxx in us-east-1a (Virginia)
http://<IP-of-lab09-web-3>   → Hello from i-xxxxx in ap-southeast-1a (Singapore)
```

web-2 and web-3 respond directly. web-1 does not — in Part 4 we restricted its SG to accept HTTP only from the ALB, so it is reachable only through the ALB (tested below).

**Test via ALB:**

```bash
# run multiple times — only web-1 (eu-west-1 Ireland) responds
for i in {1..6}; do curl -s http://<ALB_DNS_NAME> | grep Hello; done
```

Expected output — always the same instance:

```
Hello from i-xxxxx in eu-west-1a
Hello from i-xxxxx in eu-west-1a
Hello from i-xxxxx in eu-west-1a
```

Web-2 and web-3 exist but are not registered in the Target Group — ALB does not know about them.

### Screenshot

![lab09 p5 direct ip tests](images/lab09-p5-direct-ip-tests.png)
![lab09 p5 alb single target](images/lab09-p5-alb-single-target.png)
![lab09 p5 alb curl loop](images/lab09-p5-alb-curl-loop.png)

### Notes

This is the key point — Route 53 and ALB only route to registered targets. Adding an instance to the same VPC or region means nothing until you register it in the Target Group.

---

## Part 6 — Create Alias Record and Test Domain

### What I did

Pointed the domain to the ALB using a Route 53 Alias A record, then verified it from the terminal.

### Click by click

Route 53 → **Hosted zones** → select your domain → **Create record**

| Field | Value |
| ----- | ----- |
| Record name | leave empty (root domain) |
| Record type | A |
| Alias | Yes |
| Route traffic to | Alias to Application and Classic Load Balancer |
| Region | eu-west-1 |
| Load balancer | select `lab09-alb` |
| Routing policy | Simple routing |

→ **Create records**

**Verify from terminal:**

```bash
# check A record resolves
dig your-domain.com

# check with nslookup
nslookup your-domain.com

# test the full request
curl http://your-domain.com
```

**Test in browser:**

```
http://your-domain.com
```

Should show: `Hello from i-xxxxx in eu-west-1a`

### Screenshot

![lab09 p6 alias record](images/lab09-p6-alias-record.png)

![lab09 p6 dig result](images/lab09-p6-dig-result.png)

### Notes

Alias record = free, works on root domain, points to AWS resource by name. CNAME = charged per query, cannot be used on root domain. Always use Alias for AWS resources.

---

## Part 7 — Simple A Record with TTL Test

### What I did

Created a simple A record pointing to one EC2 instance, set a low TTL, tested it with dig and curl, then changed the IP to another instance to observe TTL behaviour.

### Click by click

Route 53 → Hosted zones → select domain → **Create record**

| Field | Value |
| ----- | ----- |
| Record name | `test` |
| Record type | A |
| Value | Public IP of `lab09-web-1` |
| TTL | 60 (seconds) |
| Routing policy | Simple |

→ **Create records**

Test from terminal:

```bash
# full output — check the record resolves and see TTL 60 in the ANSWER section
dig test.oscaroskiaws.click @ns-328.awsdns-41.com

# short version — IP only
dig test.oscaroskiaws.click @ns-328.awsdns-41.com +short
```

Expected: `<IP>` (web-1) with TTL `60` in the ANSWER section

Now change the IP to web-2 and verify the record updates:

Route 53 → Hosted zones → select `test` record → Edit → change Value to Public IP of `lab09-web-2` → Save

```bash
# ~30 seconds after saving — returns the new IP
dig test.oscaroskiaws.click @ns-328.awsdns-41.com +short
```

Expected: Public IP of `lab09-web-2`

### Screenshot

![lab09 p7 a record](images/lab09-p7-a-record.png)

![lab09 p7 dig result](images/lab09-p7-dig-result.png)

![lab09 p7 ttl test](images/lab09-p7-ttl-test.png)

### Notes

TTL = how long DNS resolvers cache the answer. With TTL=60, old IP can still be served for up to 60 seconds after you change it. In production use low TTL (60-300s) before planned IP changes, then increase back to 3600s after.

---

## Part 8 — CNAME Record pointing to ALB

### What I did

Created a CNAME record for `www.your-domain.com` pointing to the ALB DNS name, then opened it in the browser.

### Click by click

Route 53 → Hosted zones → select domain → **Create record**

| Field          | Value                                                             |
| -------------- | ----------------------------------------------------------------- |
| Record name    | `www`                                                             |
| Record type    | CNAME                                                             |
| Value          | ALB DNS name ( `<ALB_DNS_NAME>`) |
| TTL            | 300                                                               |
| Routing policy | Simple                                                            |

→ **Create records**

**Test from terminal:**

```bash
# check CNAME resolves — shows the chain: www → ALB DNS → IP
dig www.oscaroskiaws.click @ns-328.awsdns-41.com

```

### Screenshot
![lab09 p8 cname record](images/lab09-p8-cname-record.png)

![lab09 p8 dig cname](images/lab09-p8-dig-cname.png)

---

**Now create an Alias record for comparison:**

Route 53 → Hosted zones → select domain → **Create record**

| Field | Value |
| ----- | ----- |
| Record name | `alb` |
| Record type | A |
| Alias | Yes |
| Route traffic to | Alias to Application and Classic Load Balancer |
| Region | eu-west-1 |
| Load balancer | select `lab09-alb` |
| Routing policy | Simple |

→ **Create records**

**Compare CNAME vs Alias with dig:**

```bash
# CNAME — shows the full chain (www → ALB DNS → IP)
dig www.oscaroskiaws.click @ns-328.awsdns-41.com

# Alias — resolves directly to IP, no intermediate CNAME chain
dig alb.oscaroskiaws.click @ns-328.awsdns-41.com
```

### Screenshot

![lab09 p8 alias record](images/lab09-p8-alias-record.png)

![lab09 p8 dig comparison](images/lab09-p8-dig-comparison.png)

### Notes

CNAME cannot be used on the root domain (example.com) — only on subdomains (www.example.com). For root domain always use Alias record. CNAME is charged per query in Route 53 — Alias records are free for AWS resources. In the `dig` output you will see the difference: CNAME shows the full chain (`www` → ALB DNS name → IP), Alias resolves directly to IP with no intermediate hop.

---

## Part 9 — Weighted Routing Policy

### What I did

Created two weighted records to split traffic 70% / 30% between the ALB and a single EC2, simulating A/B testing.

### Click by click

Route 53 → Hosted zones → select domain → **Create record**

**Record 1 (70% — ALB):**

| Field | Value |
| ----- | ----- |
| Record name | `weighted` |
| Record type | A — Alias → ALB |
| Routing policy | Weighted |
| Weight | 70 |
| Record ID | `primary` |

**Record 2 (30% — single EC2):**

| Field          | Value                      |
| -------------- | -------------------------- |
| Record name    | `weighted`                 |
| Record type    | A                          |
| Value          | Public IP of `lab09-web-2` |
| Routing policy | Weighted                   |
| Weight         | 30                         |
| Record ID      | `secondary`                |

**Verify from terminal:**

```bash
# run 10 times — expect ~7 from ALB, ~3 from EC2
for i in {1..10}; do dig weighted.oscaroskiaws.click @ns-328.awsdns-41.com +short; echo "---"; done

```

### Screenshot

![lab09 p9 weighted records](images/lab09-p9-weighted-records.png)

![lab09 p9 weighted test](images/lab09-p9-weighted-test.png)

### Notes

Weighted routing = A/B testing, blue/green deployments, gradual traffic migration. Weights are relative — 7+3

---

## Part 10 — Latency Routing Policy

### What I did

Created Latency records for each EC2 instance in different AWS Regions. Route 53 automatically routes traffic to the instance with the lowest latency for the user.

### Click by click

Route 53 → Hosted zones → select domain → **Create record**

**Record 1 — eu-west-1 (Ireland):**

| Field | Value |
| ----- | ----- |
| Record name | `latency` |
| Record type | A |
| Value | Public IP of `lab09-web-1` |
| Routing policy | Latency |
| Region | eu-west-1 |
| Record ID | `web-1-latency` |

**Record 2 — us-east-1 (Virginia):**

| Field | Value |
| ----- | ----- |
| Record name | `latency` |
| Record type | A |
| Value | Public IP of `lab09-web-2` |
| Routing policy | Latency |
| Region | us-east-1 |
| Record ID | `web-2-latency` |

**Record 3 — ap-southeast-1 (Singapore):**

| Field | Value |
| ----- | ----- |
| Record name | `latency` |
| Record type | A |
| Value | Public IP of `lab09-web-3` |
| Routing policy | Latency |
| Region | ap-southeast-1 |
| Record ID | `web-3-latency` |

→ **Create records**

**Test from terminal:**

```bash
# check which instance Route 53 returns based on the caller's location
dig latency.oscaroskiaws.click @ns-328.awsdns-41.com +short

# run multiple times — always returns the same IP (lowest latency region from Paris = eu-west-1)
for i in {1..5}; do dig latency.oscaroskiaws.click @ns-328.awsdns-41.com +short; done
```

**Expected**: always the Public IP of `lab09-web-1` — the test instance queries from eu-west-3 (Paris), so eu-west-1 (Ireland) wins every time. Unlike weighted routing, the answer never changes for the same caller location.
### Screenshot

![lab09 p10 latency records](images/lab09-p10-latency-records.png)

![lab09 p10 latency test](images/lab09-p10-latency-test.png)

### Notes

Route 53 measures latency from the query source to each AWS region and returns the record from the closest one. Verified from the test instance in eu-west-3 (Paris) — always returns eu-west-1 (Ireland). Testing other regions would require querying from US/Asia

---

## Part 11 — Calculated Health Check

### What I did

Created two child health checks (one for ALB, one for a single EC2) and combined them into a parent calculated health check using OR logic. This shows that even when one child fails, the parent can still be healthy.

### Click by click

**Child Health Check 1 — ALB:**

Route 53 → **Health checks** → **Create health check**

| Field               | Value                |
| ------------------- | -------------------- |
| Name                | `lab09-child-hc-alb` |
| What to monitor     | Endpoint             |
| Protocol            | HTTP                 |
| Specify endpoint by | Domain name          |
| Domain name         | ALB DNS name         |
| Path                | `/` (default)        |

→ **Create health check**

**Child Health Check 2 — EC2 instance:**

Route 53 → **Health checks** → **Create health check**

| Field               | Value                      |
| ------------------- | -------------------------- |
| Name                | `lab09-child-hc-ec2`       |
| What to monitor     | Endpoint                   |
| Protocol            | HTTP                       |
| Specify endpoint by | IP address                 |
| IP address          | Public IP of `lab09-web-2` |
| Port                | 80 (default)               |
| Path                | `/` (default)              |

→ **Create health check**

Wait until both show **Healthy**

**Parent Calculated Health Check:**

Route 53 → **Health checks** → **Create health check**

| Field                    | Value                                          |
| ------------------------ | ---------------------------------------------- |
| Name                     | `lab09-calculated-hc`                          |
| What to monitor          | Status of other health checks (calculated)     |
| Health checks to monitor | `lab09-child-hc-alb`, `lab09-child-hc-ec2`     |
| Report healthy when      | At least 1 of 2 health checks are healthy (OR) |

→ **Create health check**

**Simulate failure — remove port 80 from EC2 web-2 Security Group:**

EC2 → Security Groups → `lab09-ec2-sg` (in us-east-1) → **Edit inbound rules** → delete the HTTP port 80 rule → **Save rules**

Wait ~60 seconds → health checkers can no longer reach web-2 on port 80

Check Route 53 → Health checks:
- `lab09-child-hc-ec2` → Unhealthy
- `lab09-child-hc-alb` → Healthy
- `lab09-calculated-hc` → **Still Healthy** (OR logic — 1 of 2 passing is enough)

**Restore — add port 80 back:**

EC2 → Security Groups → `lab09-ec2-sg` (us-east-1) → **Edit inbound rules** → add HTTP port 80 → `0.0.0.0/0` → **Save rules**

Wait ~60 seconds → `lab09-child-hc-ec2` becomes **Healthy** again

### Screenshot

![lab09 p11 child hc alb](images/lab09-p11-child-hc-alb.png)

![lab09 p11 child hc ec2](images/lab09-p11-child-hc-ec2.png)

![lab09 p11 calculated hc](images/lab09-p11-calculated-hc.png)

![lab09 p11 ec2 http rule removed](images/lab09-p11-ec2-http-rule-removed.png)

![lab09 p11 simulated failure](images/lab09-p11-simulated-failure.png)

### Notes

Calculated health check = parent that aggregates up to 256 child health checks using OR / AND / NOT logic. Use case: during maintenance on one server, set the child HC for that server to fail — but the parent stays healthy because other servers are still up. Route 53 never stops routing traffic.

---

## Part 12 — Failover Routing Policy

### What I did

Created a health check on the ALB and Failover records — primary points to ALB, secondary to a backup EC2. If the ALB health check fails, Route 53 automatically routes to secondary.

### Click by click

**Create Health Check:**

Route 53 → **Health checks** → **Create health check**

| Field               | Value              |
| ------------------- | ------------------ |
| Name                | `lab09-alb-health` |
| What to monitor     | Endpoint           |
| Protocol            | HTTP               |
| Specify endpoint by | Domain name        |
| Domain name         | ALB DNS name       |
| Path                | `/` (default)      |

→ **Create health check**

Wait until status = **Healthy**

**Failover Records:**

Route 53 → Hosted zones → **Create record**

**Primary:**

| Field | Value |
| ----- | ----- |
| Record name | `failover` |
| Record type | A — Alias → ALB |
| Routing policy | Failover |
| Failover record type | Primary |
| Health check | `lab09-alb-health` |
| Record ID | `primary` |

**Secondary:**

| Field                | Value                      |
| -------------------- | -------------------------- |
| Record name          | `failover`                 |
| Record type          | A                          |
| Value                | Public IP of `lab09-web-2` |
| Routing policy       | Failover                   |
| Failover record type | Secondary                  |
| Record ID            | `secondary`                |

**Verify from terminal:**

```bash
# should resolve to ALB (primary is healthy)
dig failover.oscaroskiaws.click @ns-328.awsdns-41.com
```

### Screenshot

![lab09 p7 health check healthy](images/lab09-p7-health-check-healthy.png)

![lab09 p7 failover records](images/lab09-p7-failover-records.png)

![lab09 p7 failover test](images/lab09-p7-failover-test.png)

### Notes

Primary must have a health check — without it Route 53 always routes to primary regardless of its actual state. Failover = disaster recovery at DNS level.

---

## Part 13 — Cleanup

### What I did

Removed all resources in the correct order.

### Click by click

1. Route 53 → Health checks → delete `lab09-alb-health`
2. Route 53 → Hosted zones → select domain → delete all records **except NS and SOA**
3. EC2 (eu-west-1) → Instances → terminate `lab09-web-1` and `lab09-test-ec2`
4. EC2 (us-east-1) → Instances → terminate `lab09-web-2`
5. EC2 (ap-southeast-1) → Instances → terminate `lab09-web-3`
6. EC2 (eu-west-1) → Load Balancers → delete `lab09-alb`
7. EC2 (eu-west-1) → Target Groups → delete `lab09-tg`
8. Delete `lab09-ec2-sg`, `lab09-alb-sg`, `lab09-test-sg` in each region where they were created

> ⚠️ Domain registration cannot be refunded. Disable auto-renew so it expires naturally after 1 year.

### Cleanup checklist

- [x] Health check deleted
- [x] Route 53 records deleted (NS and SOA remain — normal)
- [x] lab09-alb deleted
- [x] lab09-tg deleted
- [x] All EC2 instances terminated
- [x] All security groups deleted
- [x] Domain auto-renew disabled

---

## Summary

Registered a real domain, launched 3 EC2 instances across 3 AWS Regions (eu-west-1, us-east-1, ap-southeast-1) with nginx, put an ALB in front of them in eu-west-1 and pointed the domain via Alias record. Verified every step from the terminal using `dig` and `curl`. Tested Simple, Weighted, Latency and Failover routing policies. Key takeaways: always use Alias over CNAME for AWS resources, health checks are required for Failover routing to work, Latency routing needs instances in different regions to work properly, and `dig` is your best friend for debugging DNS.
