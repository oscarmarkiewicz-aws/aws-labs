# LAB 03 — EBS, Snapshots & AMI

## Goal

Understand EBS volumes: attach a second volume, format and mount it, create a snapshot, restore it in a different AZ, set up a Recycle Bin rule, create a custom AMI and launch a new instance from it.

---

## Part 1 — Check root EBS volume

### What I did

Checked the root EBS volume attached to the existing EC2 instance.

### Click by click

EC2 → Instances → select instance → **Storage** tab → Block devices → click Volume ID

Check:

- Volume ID
- Size
- Type (should be gp3)
- Encrypted
- Delete on termination (default = Yes for root volume)
- Device name (/dev/xvda)

### Screenshot
![lab03 part1 instance storage tab](images/lab03-part1-instance-storage-tab.png)
![lab03 part1 root volume details](images/lab03-part1-root-volume-details.png)
### Notes

Root EBS volume is created automatically with the instance.  Root volume is in the same AZ as the instance.

---

## Part 2 — Create and attach a second EBS volume

### What I did

Created an extra EBS volume in the same AZ as my EC2 instance and attached it.

### Click by click

First check your instance AZ:

EC2 → Instances → select instance → **Details** tab → Availability Zone → note it down (in my case - eu-west-3c)
![lab03 part 2 check az](images/lab03-part-2-check-az.png)

Then create the volume:

EC2 → Elastic Block Store → **Volumes** → Create volume

| Field             | Value                |
| ----------------- | -------------------- |
| Type              | gp3                  |
| Size              | 8 GiB                |
| Availability Zone | same as EC2 instance |
| Encryption        | Enabled              |
| Name tag          | lab03-extra-ebs      |

→ **Create volume**

Attach to instance:

Volumes → select `lab03-extra-ebs` → **Actions** → Attach volume → select instance → device name `/dev/sdf` → **Attach**

### Screenshot
![lab03 volume created](images/lab03-volume-created.png)

![lab03 volume attached](images/lab03-volume-attached.png)
### Notes

EBS volume must be in the same AZ as the EC2 instance. After attaching, Linux may show it as /dev/xvdf or /dev/nvme1n1 — use lsblk to check.

---

## Part 3 — Format, mount and use the volume

### What I did

Connected to the instance, formatted the new volume, mounted it and wrote a test file.

### Click by click

EC2 → Instances → select instance → **Connect** → EC2 Instance Connect → Connect

Run commands:

```bash
# check what disks are available
lsblk

# format the new volume (use the device name from lsblk)
sudo mkfs -t xfs /dev/nvme1n1 (device name in aws controle differs)

# create mount point
sudo mkdir /data

# mount the volume
sudo mount /dev/nvme1n1 /data

# verify mount
df -h

# write a test file
echo "Hello from EBS Lab 03" | sudo tee /data/test-ebs.txt

# verify file
cat /data/test-ebs.txt
```

### Screenshot
![lab03 lsblk](images/lab03-lsblk.png)
 ![lab03 mounted](images/lab03-mounted.png) ![lab03 testfile](images/lab03-testfile.png)

### Notes

mkfs formats the volume — only do this on a new empty volume, not on a volume with data. The device name in AWS Console (/dev/sdf) may differ from what Linux shows — in this case it showed as /dev/nvme1n1 instead of /dev/xvdf. Always use lsblk first to confirm the correct device name before mounting or formatting.

---

## Part 4 — Create a snapshot

### What I did

Created a snapshot of the extra EBS volume as a backup.

### Click by click

EC2 → Elastic Block Store → Volumes → select `lab03-extra-ebs` → **Actions** → Create snapshot

|Field|Value|
|---|---|
|Description|lab03 EBS snapshot|

→ **Create snapshot**

Wait until Status = **completed**

### Screenshot

![lab03 part4 snapshot created](images/lab03-part4-snapshot-created.png)
![lab03 part4 snapshot details](images/lab03-part4-snapshot-details.png)

### Notes

Snapshot is incremental — first snapshot copies everything, subsequent ones copy only changes. Snapshots are stored in S3 (managed by AWS, you don't see the bucket). Snapshots can be copied to another Region for disaster recovery.

---

## Part 5 — Restore snapshot in a different AZ

### What I did

Created a new volume from the snapshot in a different AZ to simulate restore in another location.

### Click by click

EC2 → Elastic Block Store → **Snapshots** → select the snapshot → **Actions** → Create volume from snapshot

| Field             | Value                           |
| ----------------- | ------------------------------- |
| Volume type       | gp3                             |
| Size              | 8 GiB (or bigger)               |
| Availability Zone | different AZ than original - 3b |

→ **Create volume**

### Screenshot

![lab03 created restored volume](images/lab03-created-restored-volume.png)

![lab03 restored volume details](images/lab03-restored-volume-details.png)
![lab03 created restored volume](images/lab03-created-restored-volume.png)
### Notes

This is how you move data between AZs — snapshot → restore in new AZ. You can also copy a snapshot to another Region first, then restore there.

---

## Part 6 — Copy snapshot to another Region

### What I did

Copied the snapshot to another AWS Region for disaster recovery simulation.

### Click by click

Snapshots → select snapshot → **Actions** → Copy snapshot

| Field              | Value                    |
| ------------------ | ------------------------ |
| Destination Region | eu-west-1 (or any other) |
| Description        | lab03 cross-region copy  |

→ **Copy snapshot**

### Screenshot

![lab03 snapshot copied](images/lab03-snapshot-copied.png)

![lab03 snapshot copy in diif region](images/lab03-snapshot-copy-in-diif-region.png)
### Notes

Cross-region snapshot copy = disaster recovery baseline. The copied snapshot appears in the destination region's Snapshots list. Remember to delete it after the lab to avoid costs.

---

## Part 7 — Recycle Bin retention rule

### What I did

Created a Recycle Bin retention rule to protect snapshots from accidental deletion.

### Click by click

Search for **Recycle Bin** in AWS Console → **Create retention rule**

|Field|Value|
|---|---|
|Name|lab03-retention-rule|
|Resource type|EBS Snapshots|
|Retention period|1 day|

→ **Create retention rule**

To test: delete a snapshot → go to Recycle Bin → Resources → find the snapshot → **Recover**

### Screenshot

![lab03 recycle bin](images/lab03-recycle-bin.png)
![lab03 deleted snapshot for recyclebin check](images/lab03-deleted-snapshot-for-recyclebin-check.png)
![lab03 bin ressource after deletingsnapshot](images/lab03-bin-ressource-after-deletingsnapshot.png)
![lab03 succesful recover](images/lab03-succesful-recover.png)

### Notes

Without Recycle Bin, deleted snapshots are gone permanently. Recycle Bin gives you a recovery window before permanent deletion.

---

## Part 8 — Create a custom AMI

### What I did

Created a custom AMI from the running EC2 instance that has nginx installed. This captures the full state of the instance so new instances launched from this AMI will have nginx pre-installed.

### Click by click

Make sure nginx is installed and running on the instance first:

```bash
sudo dnf install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
sudo systemctl status nginx
```

Then create the AMI:

EC2 → Instances → select instance → **Actions** → Image and templates → **Create image**

| Field             | Value                                                            |
| ----------------- | ---------------------------------------------------------------- |
| Image name        | lab03-nginx-ami                                                  |
| Image description | Amazon Linux 2023 with nginx pre-installed                       |
| Reboot instance   | checked (default) — instance restarts to ensure data consistency |

→ **Create image**

EC2 → **AMIs** → wait until Status = **available**

### Screenshot

![lab03 nginx confirmed for ami](images/lab03-nginx-confirmed-for-ami.png)
![lab03 ami created1](images/lab03-ami-created1.png)
![lab03 ami created](images/lab03-ami-created.png)

### Notes

AMI = snapshot of the full instance: OS + software + configuration. AMI is region-specific — to use in another region you must copy it first. Creating AMI reboots the instance by default (Reboot instance = checked) to ensure data consistency. All volumes attached to the instance at the time of AMI creation are included in the AMI — including extra volumes. Detach any volumes you don't want in the AMI before creating it.

---

## Part 9 — Launch instance from custom AMI

### What I did

Launched a new EC2 instance from the custom AMI to verify nginx comes pre-installed.

### Click by click

EC2 → **AMIs** → select `lab03-nginx-ami` → **Launch instance from AMI**

| Field                 | Value                             |
| --------------------- | --------------------------------- |
| Name                  | lab03-from-ami                    |
| Instance type         | t3.micro                          |
| Key pair              | existing key pair                 |
| Security Group        | existing SG with HTTP 80 + SSH 22 |
| Auto-assign public IP | Enable (default)                  |

→ **Launch instance**

Wait until running, then connect:

EC2 Instance Connect → check nginx is already running:

```bash
sudo systemctl status nginx
```

Open public IP in browser — nginx page should load immediately without installing anything.

### Screenshot
![lab03 instance from ami 0](images/lab03-instance-from-ami-0.png)

![lab03 instance from ami 1](images/lab03-instance-from-ami-1.png)

![lab03 nginx from ami](images/lab03-nginx-from-ami.png)
![lab03 nginx from ami check](images/lab03-nginx-from-ami-check.png)

### Notes

This is the power of AMI — pre-baked images speed up deployment significantly. In real environments AMIs are used to launch identical instances in Auto Scaling Groups. The new instance has nginx already running — no User Data script needed.

---

## Part 10 — Cleanup

### What I did

Cleaned up all resources created in this lab.

AWS Console:

1. EC2 → Instances → terminate `lab03-from-ami`
2. EC2 → Instances → terminate `lab03`
3. EC2 → Volumes → detach and delete `lab03-extra-ebs`
4. EC2 → Volumes → delete restored volume from Part 5
5. EC2 → Snapshots → delete snapshot
6. EC2 → Snapshots → go to destination region → delete copied snapshot
7. EC2 → AMIs → deregister `lab03-nginx-ami`
8. EC2 → Snapshots → delete AMI snapshot (created automatically with AMI)
9. Recycle Bin → delete retention rule

### Cleanup checklist

- [x] lab03-from-ami instance terminated
- [x] lab03-extra-ebs volume deleted
- [x] Restored volume deleted
- [x] Snapshot deleted
- [x] Cross-region snapshot deleted
- [x] AMI deregistered
- [x] AMI snapshot deleted
- [x] Recycle Bin rule deleted
- [x] lab03 instance terminated
- [x] Recycle Bin rule deleted in eu-west-1

---

## Summary

In this lab I:

- Attached and formatted a second EBS volume
- Mounted it, wrote a file, verified the data
- Created a snapshot and restored it in a different AZ
- Copied a snapshot to another Region
- Set up a Recycle Bin retention rule
- Created a custom AMI with nginx pre-installed
- Launched a new instance from that AMI and confirmed nginx was ready immediately

Key takeaway: EBS volumes are AZ-specific. Snapshots break that barrier — they can be restored in any AZ or copied to any Region. AMIs go further — they capture the full instance state for repeatable deployments.
