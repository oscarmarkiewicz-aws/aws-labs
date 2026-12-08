# LAB 10 — S3 Versioning & Lifecycle

## Goal

Create an S3 bucket, enable versioning, upload multiple versions of the same object, delete and restore an object using version history, then set up a lifecycle rule that automatically transitions and expires objects.

```
Upload v1 → Upload v2 → Delete (delete marker created) → Restore v1
+ Lifecycle rule: transition to IA after X days → expire after Y days
```

---

## Part 1 — Create bucket with versioning enabled

### What I did

Created a new S3 bucket and enabled versioning on it.

### Click by click

S3 → **Create bucket**

| Field               | Value                                                     |
| ------------------- | --------------------------------------------------------- |
| Bucket name         | `lab10-versioning-oscaroskiaws` (must be globally unique) |
| Bucket Versioning   | **Enable**                                                |
| Block Public Access | keep all 4 checked (default)                              |

→ **Create bucket**

### Screenshot

![lab10 part1 bucket created](images/lab10-part1-bucket-created.png)

### Notes

Versioning can be enabled at creation or turned on later — once enabled it can only be **suspended**, never fully disabled again.

---

## Part 2 — Upload multiple versions of the same object

### What I did

Uploaded the same file twice with different content, and checked the version history.

### Click by click

Upload a file from local source (coffe.jpg)

Bucket → **Upload** → select `coffee.jpg` → **Upload**

Bucket → **Upload** → select the same `coffee.jpg` again → **Upload**

Bucket → click on `coffee.jpg` → **Versions** tab Should show 2 versions, each with its own **Version ID**.

### Screenshot

![lab10 part2 versions](images/lab10-part2-versions.png)

### Notes

Every upload with the same key creates a new version — nothing gets overwritten, the old version is just no longer the "current" one.

---

## Part 3 — Delete an object and restore a previous version

### What I did

Deleted the object (creating a delete marker), then restored the previous version.

### Click by click

Bucket → select `coffe.jpg` → **Delete** → confirm

Bucket → toggle **Show versions** — you'll see a **delete marker** on top of the version stack, object appears "gone" in the normal view

To restore: select the delete marker → **Delete** (this removes the delete marker itself) — object reappears with its last version as current

Or: select the old version directly → **Actions** → **Copy** → paste back as the current version

### Screenshot

![lab10 part3 delete marker](images/lab10-part3-delete-marker.png)

![lab10 part3 restored](images/lab10-part3-restored.png)

### Notes

Deleting an object with versioning enabled never actually erases data — it just adds a delete marker on top. Removing the delete marker "undeletes" it. This is why versioning protects against accidental deletion.

---

## Part 4 — Create a Lifecycle rule

### What I did

Created a lifecycle rule to transition objects to a cheaper storage class after a set number of days, and expire them after a longer period.

### Click by click

Bucket → **Management** tab → **Create lifecycle rule**

| Field | Value |
| --- | --- |
| Rule name | `lab10-lifecycle` |
| Scope | Apply to all objects in the bucket |

**Lifecycle rule actions:**

| Action | Value |
| --- | --- |
| Transition current versions | Standard-IA after 30 days |
| Transition noncurrent versions | Glacier Flexible Retrieval after 60 days |
| Expire current versions | after 365 days |
| Permanently delete noncurrent versions | after 180 days |

→ **Create rule**

### Screenshot
![lab10 part4 lifecycle rule](images/lab10-part4-lifecycle-rule.png)

### Notes

Lifecycle rules apply to future days from now — you won't see immediate effects in the console, this is meant to run automatically over time. Noncurrent versions (old versions kept because of versioning) can be lifecycled separately from the current version — useful so old versions don't sit forever in expensive Standard storage.

---

## Part 5 — Cleanup

### What I did

Removed the test objects and deleted the bucket.

### Click by click

1. Bucket → select all objects/versions (**Show versions** on) → **Delete**
2. Confirm permanent deletion of all versions and delete markers
3. S3 → select bucket → **Delete bucket** → type bucket name to confirm

### Cleanup checklist

- [x] All object versions deleted
- [x] Delete markers cleared
- [x] Bucket deleted

---

## Summary

Enabled versioning on an S3 bucket, uploaded multiple versions of the same file, deleted an object and restored it by removing the delete marker, and set up a lifecycle rule to automatically transition and expire objects over time.
