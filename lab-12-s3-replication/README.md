# LAB 12 — S3 Replication (CRR)

## Goal

Set up Cross-Region Replication (CRR) between two S3 buckets in different regions, and verify that new objects replicate automatically while existing objects do not.

```
Source bucket (Region A) --replication rule--> Destination bucket (Region B)
Requires versioning enabled on BOTH buckets
```

---

## Part 1 — Create the source bucket

### What I did

Created the source bucket in the primary region, with versioning enabled.

### Click by click

S3 → **Create bucket**

| Field             | Value                       |
| ----------------- | --------------------------- |
| Bucket name       | `lab12-source-oscaroskiaws` |
| Region            | eu-west-3                   |
| Bucket Versioning | Enable                      |

→ **Create bucket**

### Screenshot
![lab12 part1 source bucket](images/lab12-part1-source-bucket.png)

### Notes

Versioning is a hard requirement for replication — the option to create a replication rule won't even appear without it.

---

## Part 2 — Create the destination bucket (different region)

### What I did

Created the destination bucket in a second region, also with versioning enabled.

### Click by click

Switch region (top-right) → S3 → **Create bucket**

| Field             | Value                            |
| ----------------- | -------------------------------- |
| Bucket name       | `lab12-destination-oscaroskiaws` |
| Region            | us-east-1                        |
| Bucket Versioning | Enable                           |

→ **Create bucket**

### Screenshot

![lab12 part2 destination bucket](images/lab12-part2-destination-bucket.png)

### Notes

Bucket names are globally unique across all of AWS — the suffix on source and destination should be identical for consistency but the names as a whole must still be unique.

---

## Part 3 — Upload an object BEFORE setting up replication

### What I did

Uploaded a test object to the source bucket before the replication rule existed, to later confirm it does NOT get replicated retroactively.

### Click by click

Source bucket → **Upload** → upload `beach.jpg`

### Screenshot

![lab12 part3 object before rule](images/lab12-part3-object-before-rule.png)

### Notes

This step exists specifically to prove the "no retroactive replication" rule in Part 6 — replication only applies to objects created *after* the rule exists (unless you use S3 Batch Replication separately).

---

## Part 4 — Create the replication rule

### What I did

Created a replication rule on the source bucket pointing to the destination bucket, letting AWS create the IAM role automatically.

### Click by click

Source bucket → **Management** tab → **Create replication rule**

| Field | Value                                                |
| ------------------------ | ---------------------------------------------------- |
| Replication rule name | `lab12-crr-rule`                                     |
| Status | Enabled                                              |
| Scope | Apply to all objects                                 |
| Destination | `lab12-destination-oscaroskiaws` (browse and select) |
| IAM role | Create new role                                      |
| Replicate delete markers | leave unchecked (default)                            |

→ **Save**

### Screenshot

![lab12 part4 replication rule](images/lab12-part4-replication-rule.png)

### Notes

AWS can auto-create the IAM role needed for S3 to read from source and write to destination — no need to hand-write the policy for this lab.

---

## Part 5 — Upload a new object AFTER the rule exists

### What I did

Uploaded a second test object after the replication rule was active, and watched it appear in the destination bucket.

### Click by click

Source bucket → **Upload** → upload `coffe.jpg`

Wait ~30 seconds to a few minutes (replication is asynchronous)

Switch to destination bucket (destination region) → refresh → confirm `coffe.jpg` is present

### Screenshot

![lab12 part5 object replicated](images/lab12-part5-object-replicated.png)

### Notes

Replication is asynchronous — don't expect it instantly, give it a minute before assuming something's wrong.

---

## Part 6 — Confirm the pre-existing object was NOT replicated

### What I did

Checked the destination bucket for `beach.jpg` and confirmed it's missing.

### Click by click

Destination bucket → check object list → `beach.jpg` should be **absent**, only `coffe.jpg` should be there.

### Screenshot

![lab12 part6 no retroactive replication](images/lab12-part6-no-retroactive-replication.png)

### Notes

This confirms the key rule: replication rules only apply going forward from the moment they're created. To replicate existing objects you'd need **S3 Batch Replication** as a separate, one-time job.

---

## Part 7 — Cleanup

### What I did

Removed both buckets and their contents.

### Click by click

1. Destination bucket → empty (delete all versions) → **Delete bucket**
2. Source bucket → empty (delete all versions) → **Delete bucket**
3. IAM → Roles → delete the auto-created replication role (search for something like `s3crr_role_for_lab12-source-...`)

### Cleanup checklist

- [x] Destination bucket emptied and deleted
- [x] Source bucket emptied and deleted
- [x] Auto-created IAM replication role deleted

---

## Summary

Set up Cross-Region Replication between two versioned S3 buckets. Confirmed that an object uploaded before the replication rule existed did not replicate retroactively, while an object uploaded after the rule was created replicated automatically within a couple of minutes.
