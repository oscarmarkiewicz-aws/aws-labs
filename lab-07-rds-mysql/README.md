# LAB 07 — RDS MySQL

## Goal

Create an RDS MySQL database, connect to it via SQLectron, create a table, set up a Read Replica, take a snapshot, restore to a point in time, and clean up all resources.

```
SQLectron → RDS MySQL (Primary) → async replication → Read Replica
                    ↓
               Snapshot → Point-in-time restore
```

---

## Part 1 — Create Security Group for RDS

### What I did

Created a security group that allows MySQL traffic from my IP only.

### Click by click

EC2 → Security Groups → **Create security group**

| Field       | Value                        |
| ----------- | ---------------------------- |
| Name        | `lab07-rds-sg`               |
| Description | `Allow MySQL from my IP`     |
| VPC         | default VPC                  |

Inbound rules:

| Type         | Protocol | Port | Source   |
| ------------ | -------- | ---- | -------- |
| MySQL/Aurora | TCP      | 3306 | My IP    |

→ **Create security group**

### Screenshot

![lab07 p1 rds sg](images/lab07-p1-rds-sg.png)

### Notes

Port 3306 = MySQL default port. Source = My IP only — never open 3306 to the internet.

---

## Part 2 — Create RDS MySQL Instance

### What I did

Created an RDS MySQL instance using Dev/Test template.

### Click by click

AWS Console → search **RDS** → **Create database**

**Database creation method:**

- Full configuration

**Engine options:**

|Field|Value|
|---|---|
|Engine type|MySQL|
|Engine version|latest available|

**Template:**

- Dev/Test

**Availability and durability — Deployment options:**

|Option|What it gives you|
|---|---|
|Multi-AZ DB cluster deployment (3 instances)|Primary + 2 readable standbys, increased read capacity, reduced write latency|
|Multi-AZ DB instance deployment (2 instances)|Primary + 1 non-readable standby, automatic failover only|
|Single-AZ DB instance deployment (1 instance)|No redundancy, lowest cost|

→ **Single-AZ DB instance deployment** for this lab (cheapest, no standby needed for testing)

**Settings:**

|Field|Value|
|---|---|
|DB instance identifier|`lab07-rds`|
|Master username|`admin`|
|Master password|your password|
|Confirm password|your password|

**Instance configuration:**

|Field|Value|
|---|---|
|Instance type|db.m5.large|

**Storage:**

| Field        | Value   |
| ------------ | ------- |
| Storage type | gp2     |
| Allocated    | 20 GiB  |
| Autoscaling  | Disable |

**Connectivity:**

| Field                    | Value       |
| ------------------------ | ----------- |
| VPC                      | default VPC |
| Public access            | Yes         |
| VPC security group       | `lab07-rds-sg` (remove default) |
| Availability Zone        | No preference |

**Additional configuration:**

| Field              | Value  |
| ------------------ | ------ |
| Initial database name | `mydb` |
| Automated backups  | Enable |
| Backup retention   | 1 day  |

→ **Create database**

Wait until Status = **Available** (5-10 minutes)

### Screenshot

![lab07 p2 rds created](images/lab07-p2-rds-created.png)

### Notes

Public access = Yes required to connect from your local machine via SQLectron. In production — always No. Initial database name creates the `mydb` schema automatically.

---

## Part 3 — Find Endpoint and Port

### What I did

Located the connection details for SQLectron.

### Click by click

RDS → Databases → select `lab07-rds` → **Connectivity & security** tab

Note down:

| Field    | Value                                      |
| -------- | ------------------------------------------ |
| Endpoint | `lab07-rds.xxxxxxxxx.eu-west-3.rds.amazonaws.com` |
| Port     | `3306`                                     |

### Screenshot

![lab07 p3 endpoin](images/lab07-p3-endpoin.png)

---

## Part 4 — Connect via SQLectron

### What I did

Downloaded SQLectron and connected to the RDS instance.

### Click by click

Download SQLectron: https://github.com/sqlectron/sqlectron/releases/tag/v1.39.0
→ Download Windows `.exe` installer → install and open

SQLectron → **Add** new connection:

| Field         | Value                      |
| ------------- | -------------------------- |
| Name          | `RDSDemo`                  |
| Database type | MySQL                      |
| Server        | paste endpoint from Part 3 |
| Port          | `3306`                     |
| User          | `admin`                    |
| Password      | your password              |
| Database      | `mydb`                     |

→ **Test** → **Save** → **Connect**

### Screenshot

![lab07 p4 sqlectron connected](images/lab07-p4-sqlectron-connected.png)

### Notes

If connection fails — check Security Group inbound rule has your current IP. Your IP may have changed.

---

## Part 5 — Create Table and Insert Data

### What I did

Created a table and inserted test data via SQLectron.

### Click by click

In SQLectron query editor, run:

```sql
CREATE TABLE mytable (name VARCHAR(20), first_name VARCHAR(29));
```

→ **Execute**

Refresh left sidebar: right-click `mydb` → **Refresh** → expand **Tables** → `mytable` should appear

Insert data:

```sql
INSERT INTO mytable VALUES ('Kowalski', 'Jan');
INSERT INTO mytable VALUES ('Nowak', 'Anna');
```

→ **Execute**

Verify:

```sql
SELECT * FROM mytable;
```

### Screenshot

![lab07 p5 data inserted](images/lab07-p5-data-inserted.png)

---

## Part 6 — Create Read Replica

### What I did

Created a Read Replica of the primary RDS instance.

### Click by click

RDS → Databases → select `lab07-rds` → **Actions** → **Create read replica**

| Field                  | Value                  |
| ---------------------- | ---------------------- |
| DB instance identifier | `lab07-rds-replica`    |
| Instance type          | db.m5.large            |
| Region                 | same region (eu-west-3) |
| Public access          | Yes                    |

→ **Create read replica**

Wait until Status = **Available**

### Screenshot

![lab07 p6 replica created](images/lab07-p6-replica-created.png)

### Notes

Read Replica = async replication from primary. SELECT only — no writes. Can be promoted to standalone DB if needed.

---

## Part 7 — Create Snapshot

### What I did

Created a manual snapshot of the primary RDS instance.

### Click by click

RDS → Databases → select `lab07-rds` → **Actions** → **Take snapshot**

| Field         | Value              |
| ------------- | ------------------ |
| Snapshot name | `lab07-snapshot-1` |

→ **Take snapshot**

Wait until Status = **Available**

### Screenshot

![lab07 p7 snapshot](images/lab07-p7-snapshot.png)

### Notes

Manual snapshots are kept until you delete them — automated backups expire based on retention period. Snapshots can be used to restore to a new DB instance in any AZ.

---

## Part 8 — Restore to Point in Time

### What I did

Restored the database to a point in time to simulate disaster recovery.

### Click by click

RDS → Databases → select `lab07-rds` → **Actions** → **Restore to point in time**

| Field                  | Value                  |
| ---------------------- | ---------------------- |
| DB instance identifier | `lab07-rds-restored`   |
| Restore time           | Latest restorable time |
| Instance type          | db.m5.large            |
| VPC                    | default VPC            |
| Security group         | `lab07-rds-sg`         |

→ **Restore to point in time**

Wait until Status = **Available**

Connect via SQLectron using the new endpoint → verify `mytable` exists with data.

### Screenshot
![lab07 p8 restored](images/lab07-p8-restored.png)

![lab07 p8 restored1](images/lab07-p8-restored1.png)

### Notes

Point-in-time restore creates a NEW DB instance — it does not overwrite the original. Restore window = backup retention period (1 day in this lab).

---

## Part 9 — Cleanup

### What I did

Deleted all RDS resources in the correct order.

### Click by click

1. RDS → Databases → select `lab07-rds-restored` → **Actions** → **Delete** → uncheck final snapshot → confirm
2. RDS → Databases → select `lab07-rds-replica` → **Actions** → **Delete** → confirm
3. RDS → Databases → select `lab07-rds` → **Actions** → **Delete** → uncheck final snapshot → confirm
4. RDS → Snapshots → select `lab07-snapshot-1` → **Actions** → **Delete**
5. EC2 → Security Groups → delete `lab07-rds-sg`

> ⚠️ Delete restored and replica instances first, then primary. Deleting primary with replicas still running will fail.

### Cleanup checklist

- [x] lab07-rds-restored deleted
- [x] lab07-rds-replica deleted
- [x] lab07-rds deleted
- [x] lab07-snapshot-1 deleted
- [x] lab07-rds-sg deleted

---

## Summary

Created an RDS MySQL instance, connected via SQLectron, created a table with data. Set up a Read Replica for read scaling. Created a manual snapshot and restored to a point in time to simulate disaster recovery. All traffic secured via Security Group on port 3306.
