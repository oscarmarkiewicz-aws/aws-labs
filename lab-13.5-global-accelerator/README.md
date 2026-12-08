# LAB 13.5 — Global Accelerator

## Goal

Set up AWS Global Accelerator in front of two EC2 instances in two different regions, configure health checks so it can fail over between them, and verify with a browser (and optionally a VPN) which region is actually serving traffic.

```
User → Global Accelerator (2 static Anycast IPs) → Listener → Endpoint Group (Region 1) → EC2 #1
                                                              → Endpoint Group (Region 2) → EC2 #2
```

---

## Part 1 — Launch EC2 instance in Region 1

### What I did

Launched an EC2 instance in Region 1 with httpd installed via user data, showing a "Hello World" message with the hostname.

### Click by click

EC2 → **Launch instance**

| Field                 | Value                                                                  |
| --------------------- | ---------------------------------------------------------------------- |
| Name                  | `lab13.5-region-eu-west-3`                                             |
| AMI                   | Amazon Linux 2023 (latest)                                             |
| Instance type         | t3.micro                                                               |
| Key pair              | Proceed without a key pair                                             |
| Security group        | Create security group → check **Allow HTTP traffic from the internet** |
| Auto-assign public IP | Enable (default)                                                       |

User data:

```bash
#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
systemctl enable httpd
echo "<h1>Hello World from $(hostname -f) - Region eu-west-3</h1>" > /var/www/html/index.html
```

→ **Launch instance**

### Screenshot
![lab135 part1 region1 instance](images/lab135-part1-region1-instance.png)

### Notes

Amazon Linux 2023 primarily uses `dnf`, but `yum` still works as an alias — so the script runs unchanged. `hostname -f` prints the instance's private DNS name, so you can visually confirm which instance answered. HTTP rule is added right in the launch wizard instead of as a separate step afterward — no need to edit a security group after the fact. No key pair needed since EC2 Instance Connect works without one.

---

## Part 2 — Launch EC2 instance in Region 2

### What I did

Switched to a second region, launched a second EC2 instance with the same httpd setup.

### Click by click

Switch region in AWS Console top-right → repeat EC2 launch:

| Field | Value |
| --- | --- |
| Name | `lab13.5-region-ap-northeast-1` |
| AMI | Amazon Linux 2023 (latest) |
| Instance type | t3.micro |
| Key pair | Proceed without a key pair |
| Security group | Create security group → check **Allow HTTP traffic from the internet** |
| Auto-assign public IP | Enable (default) |

User data:

```bash
#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
systemctl enable httpd
echo "<h1>Hello World from $(hostname -f) - Region ap-northeast-1</h1>" > /var/www/html/index.html
```

→ **Launch instance**

### Screenshot

![lab135 part2 region2 instance](images/lab135-part2-region2-instance.png)

### Notes

Auto-assign public IP must be on — without a public IP nothing outside the VPC can reach the instance, no matter what the security group says. Security groups are region-scoped — can't reuse the one from Region 1, the wizard creates a fresh one here too.

---

## Part 3 — Create the Accelerator + Listener

### What I did

Created a Global Accelerator with one listener on port 80.

### Click by click

Search **Global Accelerator** → **Create accelerator**

| Field             | Value                 |
| ----------------- | --------------------- |
| Name              | `lab13.5-accelerator` |
| Listener protocol | TCP                   |
| Listener port     | 80                    |

→ **Next**

### Screenshot

![lab135 part3 accelerator listener](images/lab135-part3-accelerator-listener.png)

### Notes

One listener is enough — it's not "one listener per region." The listener just defines which port/protocol clients connect to; routing to the right region happens at the endpoint group level.

---

## Part 4 — Create Endpoint Groups + Health Checks

### What I did

Created two endpoint groups, one per region, each with a health check pointing at `/`.

### Click by click

Still in accelerator creation (or Accelerator → Listener → **Add endpoint group**):

**Endpoint group 1:**

| Field                 | Value      |
| --------------------- | ---------- |
| Region                | eu-west-3  |
| Traffic dial          | 100%       |
| Health check port     | 80         |
| Health check protocol | HTTP       |
| Health check path     | `/`        |
| Health check interval | 30 seconds |

**Endpoint group 2:**

| Field                 | Value          |
| --------------------- | -------------- |
| Region                | ap-northeast-1 |
| Traffic dial          | 100%           |
| Health check port     | 80             |
| Health check protocol | HTTP           |
| Health check path     | `/`            |
| Health check interval | 30 seconds     |

→ **Create**

### Screenshot

![lab135 part4 endpoint groups](images/lab135-part4-endpoint-groups.png)

### Notes

Health check is what makes failover possible — without it, Global Accelerator has no way to know a region is down.

---

## Part 5 — Add EC2 instances as endpoints

### What I did

Added each EC2 instance to its matching endpoint group.

### Click by click

Endpoint group (Region 1) → **Add endpoint**
→ Endpoint type: EC2 instance → select `lab13.5-region-eu-west-3` → weight 128 → **Add**

Endpoint group (Region 2) → **Add endpoint**
→ Endpoint type: EC2 instance → select `lab13.5-region-ap-northeast-1` → weight 128 → **Add**

then **CREATE ACCELERATOR**

Wait until accelerator status = **Deployed** and both endpoints show **Healthy**.

### Screenshot

![lab135 part5 endpoints healthy](images/lab135-part5-endpoints-healthy.png)

### Notes

Weight controls traffic split within a healthy region if you have multiple endpoints in the same group — not relevant here since it's one endpoint per group.

---

## Part 6 — Test in browser (static IPs)

### What I did

Copied the accelerator's static IP addresses and tested in the browser.

### Click by click

Global Accelerator → `lab135-accelerator` → copy one of the two **static IP addresses**

Open in browser:

```
http://<STATIC_IP>
```

Should show "Hello World from `<hostname>` - Region 1" or "- Region 2" depending on which region is closest/healthy.

### Screenshot

![lab135 part6 browser test](images/lab135-part6-browser-test.png)

### Notes

Both static IPs route to the same accelerator — Global Accelerator picks the best region for you automatically based on health + proximity, you don't choose it manually.

---

## Part 7 — Test failover

### What I did

Stopped the instance in the region currently serving traffic, and confirmed Global Accelerator switched to the other region.

### Click by click

EC2 → select the instance currently serving traffic → **Instance state → Stop**

Wait ~1-2 minutes for the health check to mark it Unhealthy (Global Accelerator console → endpoint group → check health status)

Refresh the browser at the same static IP:

```
http://<STATIC_IP>
```

Should now show the **other** region's message.

### Screenshot
![lab135 part7 failover test](images/lab135-part7-failover-test.png)
### Notes

This is the core value of Global Accelerator vs plain DNS-based failover (like Route 53) — no DNS TTL/propagation delay, since it's routing at the network layer with static IPs, not resolving a domain.

---

## Part 8 — Test with VPN (optional, geographic routing)

### What I did

Turned back the stopped instance so the check can be real. Connected to a VPN simulating a different geographic location and checked if Global Accelerator routed to a different (closer) region.

### Click by click

Connect VPN → choose a location closer to the *other* region than your real location

Open in browser:

```
http://<STATIC_IP>
```

Compare which region answers vs. without VPN.

### Screenshot

![lab135 part8 vpn test](images/lab135-part8-vpn-test.png)

### Notes

Global Accelerator uses AWS's global network and Anycast IPs — routing decisions are based on client proximity to AWS edge locations, so changing your apparent location via VPN can change which region answers, similar to how CloudFront/Route 53 latency routing behaves.

---

## Part 9 — Cleanup

### What I did

Removed all resources created in this lab, in both regions.

### Click by click

1. Global Accelerator → `lab135-accelerator` → disable it first (required before deletion) → wait until disabled → **Delete**
2. EC2 (Region 1) → terminate `lab13.5-region-eu-west-3`
3. EC2 (Region 2) → terminate `lab13.5-region-ap-northeast-1`
4. EC2 → Security Groups → delete the auto-created security group for each instance in both regions

### Cleanup checklist

- [x] Global Accelerator disabled and deleted
- [x] lab13.5-region-eu-west-3 terminated
- [x] lab13.5-region-ap-northeast-1 terminated
- [x] Security group deleted (Region 1)
- [x] Security group deleted (Region 2)

---

## Summary

Set up Global Accelerator in front of two EC2 instances in two different regions, using one listener and two endpoint groups (not two listeners). Created a security group inline during instance launch with the HTTP rule already included, instead of editing the default SG afterward. Verified traffic routing via static Anycast IPs, tested automatic failover by taking down the active region's instance, and optionally tested geographic routing behavior with a VPN.
