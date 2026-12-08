# LAB 08 — ElastiCache Redis

## Goal

Create an ElastiCache Redis cluster, connect to it from an EC2 instance using redis-cli, test basic cache operations (SET/GET), and clean up all resources.

```
EC2 instance → redis-cli → ElastiCache Redis cluster
                                    ↓
                            SET key value (write to cache)
                            GET key       (read from cache)
```

---

## Part 1 — Create Security Group for EC2

### What I did

Created a security group for the EC2 instance with SSH access.

### Click by click

EC2 → Security Groups → **Create security group**

| Field       | Value                    |
| ----------- | ------------------------ |
| Name        | `lab08-ec2-sg`           |
| Description | `SSH access for lab08`   |
| VPC         | default VPC              |

Inbound rules:

| Type | Protocol | Port | Source      |
| ---- | -------- | ---- | ----------- |
| SSH  | TCP      | 22   | My IP       |

→ **Create security group**

### Screenshot

![lab08 p1 ec2 sg](images/lab08-p1-ec2-sg.png)

---

## Part 2 — Create Security Group for ElastiCache

### What I did

Created a security group for ElastiCache that only allows Redis traffic from the EC2 security group.

### Click by click

EC2 → Security Groups → **Create security group**

| Field       | Value                            |
| ----------- | -------------------------------- |
| Name        | `lab08-redis-sg`                 |
| Description | `Allow Redis from EC2 only`      |
| VPC         | default VPC                      |

Inbound rules:

| Type        | Protocol | Port | Source               |
| ----------- | -------- | ---- | -------------------- |
| Custom TCP  | TCP      | 6379 | Custom → `lab08-ec2-sg` |

→ **Create security group**

### Screenshot

![lab08 p2 redis sg](images/lab08-p2-redis-sg.png)

### Notes

Port 6379 = Redis default port. EC2 SG created first so we can reference it as source here.

---

## **Part 3 — Create ElastiCache Redis Cluster**

#### What I did

Created an ElastiCache Redis cluster using Node-based cluster with Easy create.

#### Click by click

AWS Console → search **ElastiCache** → **Get started** → **Create Redis OSS cache**

**Configuration:**

|Field|Value|
|---|---|
|Engine|Redis OSS|
|Deployment option|Node-based cluster|
|Creation method|Easy create|
|Configuration|Demo (cache.t4g.micro, 0.5 GiB — cheapest for lab)|

**Cluster info:**

|Field|Value|
|---|---|
|Name|`lab08-redis`|
|Description|optional|

**Connectivity:**

|Field|Value|
|---|---|
|Network type|IPv4|
|Subnet groups|Create a new subnet group|
|Subnet group name|`lab08-subnet-group`|
|VPC ID|default VPC (`<VPC_ID>`)|
|Subnets|leave all 3 selected (eu-west-3a, 3b, 3c)|

→ **Create**

Wait until Status = **Available** (5-10 minutes)

#### Screenshot

![lab08 p3 redis created](images/lab08-p3-redis-created.png)

#### Notes

Easy create with Demo configuration = cheapest option for lab (cache.t4g.micro). Security Group cannot be set during Easy create — add `lab08-redis-sg` after cluster creation via **Modify**. In production always enable encryption at rest and in transit.

_________

## Part 4 — Find Redis Endpoint

### What I did

Located the Redis endpoint for connecting from EC2.

### Click by click

ElastiCache → Clusters → select `lab08-redis` → **Configuration endpoint**

Note down:

| Field             | Value                                              |
| ----------------- | -------------------------------------------------- |
| Primary endpoint  | `lab08-redis.xxxxx.cache.amazonaws.com`            |
| Port              | `6379`                                             |

### Screenshot

![lab08 p4 endpoint](images/lab08-p4-endpoint.png)
`<REDIS_ENDPOINT>`:6379

---

## Part 5 — Launch EC2 Instance

### What I did

Launched an EC2 instance in the same VPC to connect to Redis.

### Click by click

EC2 → **Launch instance**

| Field          | Value              |
| -------------- | ------------------ |
| Name           | `lab08-ec2`        |
| AMI            | Amazon Linux 2023  |
| Instance type  | t3.micro           |
| Key pair       | existing key pair  |
| Security group | `lab08-ec2-sg`     |

→ **Launch instance**

Wait until Status = **Running** + 2/2 checks passed

### Screenshot

![lab08 p5 ec2 running](images/lab08-p5-ec2-running.png)

---

## Part 6 — Connect to EC2 and Install redis-cli

### What I did

Connected to EC2 via Instance Connect and installed redis-cli.

### Click by click

EC2 → Instances → select `lab08-ec2` → **Connect** → EC2 Instance Connect → **Connect**

Install redis-cli:

```bash
sudo dnf install -y redis6
```

Verify installation:

```bash
redis6-cli --version
```

### Screenshot

![lab08 p6 redis cli installed](images/lab08-p6-redis-cli-installed.png)

---

## Part 7 — Connect to Redis and Test Cache Operations

### What I did

Connected to the ElastiCache Redis cluster and tested SET/GET operations.

### Click by click

Connect to Redis (replace with your endpoint):

```bash
redis6-cli -h <REDIS_ENDPOINT> -p 6379 --tls
```
`<REDIS_ENDPOINT>`:6379

You should see the Redis prompt:

```
lab08-redis.xxxxx.cache.amazonaws.com:6379>
```

Test basic operations:

```bash
# write to cache
SET name "Oscar"

# read from cache
GET name

# write with TTL (expires in 60 seconds)
SET session "abc123" EX 60

# check TTL remaining
TTL session

# check if key exists
EXISTS name

# delete a key
DEL name
```

### Screenshot

![lab08 p7 redis test](images/lab08-p7-redis-test.png)

### Notes

SET = write to cache. GET = read from cache. EX = expiry in seconds (TTL). If GET returns nil — key doesn't exist or has expired. This is exactly how a real application uses ElastiCache — store frequently read data, set TTL so stale data expires automatically.

---

## Part 8 — Cleanup

### What I did

Removed all resources created in this lab in the correct order.

### Click by click

1. EC2 → Instances → terminate `lab08-ec2`
2. ElastiCache → Clusters → select `lab08-redis` → **Delete** → confirm
3. Wait until ElastiCache cluster is fully deleted
4. EC2 → Security Groups → delete `lab08-redis-sg`
5. EC2 → Security Groups → delete `lab08-ec2-sg`

> ⚠️ Delete ElastiCache cluster before Security Groups. Delete `lab08-redis-sg` before `lab08-ec2-sg` — redis-sg references ec2-sg so ec2-sg can't be deleted first.

### Cleanup checklist

- [x] lab08-ec2 terminated
- [x] lab08-redis cluster deleted
- [x] lab08-redis-sg deleted
- [x] lab08-ec2-sg deleted

---

## Summary

Created an ElastiCache Redis cluster, launched an EC2 instance in the same VPC, installed redis-cli and connected directly to the cluster. Tested SET/GET/TTL operations — the core of how cache works. Key takeaway: cache reduces database load by storing frequently read data in memory with automatic expiry via TTL.
