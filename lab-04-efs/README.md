# LAB 04 — EFS Shared File System

## Goal

Create an EFS file system, mount it on two EC2 instances in different Availability Zones, write a file on one instance and verify it is visible on the other.

```
EFS = shared network folder accessible by multiple EC2 instances across multiple AZs at the same time
```

---

## Part 1 — Create Security Group for EC2 instances

### What I did

Created a security group for both EC2 instances.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab04-ec2-sg`|
|Description|`SSH access for lab04 EC2 instances`|
|VPC|default VPC|

Inbound rules:

| Type | Protocol | Port | Source    |
| ---- | -------- | ---- | --------- |
| SSH  | TCP      | 22   | 0.0.0.0/0 |

→ **Create security group**

### Screenshot
![lab04 ec2 sg](images/lab04-ec2-sg.png)

### Notes

We create this first so we can reference it as the source in the EFS security group next.

---

## Part 2 — Create Security Group for EFS

### What I did

Created a security group for EFS that only allows NFS traffic from the EC2 security group.

### Click by click

EC2 → Security Groups → **Create security group**

|Field|Value|
|---|---|
|Name|`lab04-efs-sg`|
|Description|`Allow NFS access to EFS from EC2`|
|VPC|default VPC|

Inbound rules:

|Type|Protocol|Port|Source|
|---|---|---|---|
|NFS|TCP|2049|Custom → `lab04-ec2-sg`|

→ **Create security group**

### Screenshot

![lab04 efs sg](images/lab04-efs-sg.png)

### Notes

EFS uses NFS protocol on port 2049. Only instances with `lab04-ec2-sg` can reach EFS — not the open internet.

---

## Part 3 — Create EFS File System

### What I did

Created a Regional EFS file system with mount targets in multiple AZs.

### Click by click

Search **EFS** in AWS Console → **Create file system** → **Customize**

**Step 1 — File system settings:**

| Field           | Value       |
| --------------- | ----------- |
| Name            | `lab04-efs` |
| Storage class   | Regional    |
| Encryption      | Enable      |
| Throughput mode | Elastic     |

→ **Next**

**Step 2 — Network access:**

|Field|Value|
|---|---|
|VPC|default VPC|
|Security group (each AZ)|remove default → add `lab04-efs-sg`|

→ **Next** → **Next** → **Create**

### Screenshot

![lab04 efs network](images/lab04-efs-network.png)

![lab04 efs created](images/lab04-efs-created.png)

### Notes

Regional EFS = data replicated across multiple AZs automatically. Mount targets = entry points for EC2 instances per AZ. Each must use `lab04-efs-sg`.

---

## Part 4 — Launch two EC2 instances in different AZs

### What I did

Launched two EC2 instances in different Availability Zones.

### Instance A — AZ a

EC2 → Instances → **Launch instance**

| Field          | Value              |
| -------------- | ------------------ |
| Name           | `lab04-instance-a` |
| AMI            | Amazon Linux 2023  |
| Instance type  | t3.micro           |
| Key pair       | existing key pair  |
| Subnet         | eu-west-3a         |
| Security group | `lab04-ec2-sg`     |

→ **Launch instance**

### Instance B — AZ b

Same as above but:

|Field|Value|
|---|---|
|Name|`lab04-instance-b`|
|Subnet|eu-west-3b|

→ **Launch instance**

### Screenshot

![lab04 instances running](images/lab04-instances-running.png)

---

## Part 5 — Mount EFS on Instance A

### What I did

Connected to Instance A, installed EFS utils and mounted EFS.

### Click by click

EC2 → select `lab04-instance-a` → **Connect** → EC2 Instance Connect

Get your EFS mount command: EFS → select `lab04-efs` → **Attach** → copy the mount helper command (looks like `sudo mount -t efs -o tls fs-XXXXXXXXX:/ /mnt/efs`)

Run on Instance A:

```bash
# install EFS mount helper
sudo yum install -y amazon-efs-utils

# create mount point
sudo mkdir /mnt/efs

# mount EFS (replace fs-XXXXXXXXX with your EFS ID)
sudo mount -t efs -o tls <EFS_ID>:/ /mnt/efs

# verify
df -h
```

### Screenshot

![lab04 instance a mounted](images/lab04-instance-a-mounted.png)

### Notes

`-o tls` enables encryption in transit. `/mnt/efs` is a local folder — EFS is the shared storage behind it. Your EFS ID (fs-XXXXXXXXX) is in the EFS console.

---

## Part 6 — Write a file on Instance A

### What I did

Created a test file on EFS from Instance A.

### Click by click

Still on Instance A:

```bash
echo "Hello from Instance A" | sudo tee /mnt/efs/test-efs.txt
cat /mnt/efs/test-efs.txt
```

### Screenshot

![lab04 file written](images/lab04-file-written.png)

### Notes

The file is written to EFS — not to Instance A's local disk. Any instance with EFS mounted will see it immediately.

---

## Part 7 — Mount EFS on Instance B and verify

### What I did

Connected to Instance B, mounted the same EFS and verified the file from Instance A is visible.

### Click by click

Open new tab: EC2 → select `lab04-instance-b` → **Connect** → EC2 Instance Connect

```bash
sudo yum install -y amazon-efs-utils
sudo mkdir /mnt/efs
sudo mount -t efs -o tls <EFS_ID>:/ /mnt/efs
df -h
cat /mnt/efs/test-efs.txt
```

Expected result:

```
Hello from Instance A
```

### Screenshot

![lab04 file visible](images/lab04-file-visible.png)

### Notes

Same EFS ID, same file, different AZ. That is the whole point of EFS.

---

## Part 8 — Cleanup

### What I did

Removed all resources created in this lab.

### Click by click

1. EC2 → Instances → terminate `lab04-instance-a`
2. EC2 → Instances → terminate `lab04-instance-b`
3. EFS → select `lab04-efs` → **Delete**
4. EC2 → Security Groups → delete `lab04-efs-sg`
5. EC2 → Security Groups → delete `lab04-ec2-sg`

> ⚠️ Delete EFS before security groups — you cannot delete a SG still referenced by EFS mount targets.

### Cleanup checklist

- [x] lab04-instance-a terminated
- [x] lab04-instance-b terminated
- [x] lab04-efs deleted
- [x] lab04-efs-sg deleted
- [x] lab04-ec2-sg deleted

---

## Summary

Two EC2 instances in different AZs, one shared EFS file system. A file written on Instance A in eu-west-3a was immediately visible on Instance B in eu-west-3b — no copying, no syncing, same file system.
