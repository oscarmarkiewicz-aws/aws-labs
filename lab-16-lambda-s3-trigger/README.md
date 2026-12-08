# LAB 16 — Lambda + S3 Trigger + CloudWatch Debugging

## Goal

Create a Lambda function triggered by S3 uploads, confirm it runs successfully, then deliberately break it to practice finding and reading the error in CloudWatch Logs.

```
Upload file → S3 bucket → Event notification → Lambda function → CloudWatch Logs
```

---

## Part 1 — Create S3 bucket

### Click by click

S3 Console → **Create bucket**

| Field               | Value                            |
| ------------------- | -------------------------------- |
| Bucket name         | `lab16-lambda-trigger`           |
| Region              | eu-west-3                        |
| Block Public Access | keep all boxes checked (default) |

→ **Create bucket**

### Screenshot

![lab16 p1 bucket created](images/lab16-p1-bucket-created.png)
### Notes

We create the bucket in the account regional namespace.

---

## Part 2 — Create Lambda function

### Click by click

Lambda Console → **Create function**

| Field          | Value                                           |
| -------------- | ----------------------------------------------- |
| Option         | Author from scratch                             |
| Function name  | `lab16-s3-processor`                            |
| Runtime        | Python 3.15                                     |
| Execution role | Create a new role with basic Lambda permissions |

→ **Create function**

### Screenshot

![lab16 p2 function created](images/lab16-p2-function-created.png)

### Notes

The default execution role only grants CloudWatch Logs permissions — good enough since this function only reads the event and logs, doesn't touch the S3 object content.

---

## Part 3 — Write the function code (working version)

### Click by click

Lambda → `lab16-s3-processor` → **Code** tab → replace `lambda_function.py` with:

```python
import json

def lambda_handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']
        print(f"New file uploaded: {key} in bucket {bucket}")
    return {
        'statusCode': 200,
        'body': json.dumps('Processed successfully')
    }
```

→ **Deploy**

### Screenshot

![lab16 p3 working code deployed](images/lab16-p3-working-code-deployed.png)

### Notes

---

## Part 4 — Add S3 trigger

### Click by click

Lambda → `lab16-s3-processor` → **Configuration** tab → **Triggers** → **Add trigger**

| Field | Value |
|---|---|
| Source | S3 |
| Bucket | `lab16-lambda-trigger-<your-suffix>` |
| Event type | All object create events (Put) |

→ **Add**

### Screenshot

![lab16 p4 trigger added](images/lab16-p4-trigger-added.png)

### Notes

Adding the trigger this way (through the Lambda console) automatically creates the resource-based policy allowing S3 to invoke the function — no manual permission editing needed.

---

## Part 5 — Test the working version

### Click by click

S3 → `lab16-lambda-trigger-<your-suffix>` → **Upload** → upload a small test image (e.g. `coffee.jpg`)

Then: CloudWatch → Log management → `/aws/lambda/lab16-s3-processor` → latest log stream → confirm you see:

```
New file uploaded: coffee.jpg in bucket lab16-lambda-trigger-<your-suffix>
```

### Screenshot

![lab16 p5 working test success](images/lab16-p5-working-test-success.png)
### Notes

Confirms the S3 → Lambda → CloudWatch pipeline works end to end before we intentionally break it.

---

## Part 6 — Break it on purpose

### Click by click

Lambda → `lab16-s3-processor` → **Code** tab → replace the function with a version that has a deliberate bug:

```python
import json

def lambda_handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['keyy']  # typo: should be 'key'
        print(f"New file uploaded: {key} in bucket {bucket}")
    return {
        'statusCode': 200,
        'body': json.dumps('Processed successfully')
    }
```

→ **Deploy**

Upload a second test image to trigger it again:

S3 → same bucket → **Upload** → `beach.jpg`

### Screenshot

![lab16 p6 broken code deployed](images/lab16-p6-broken-code-deployed.png)
### Notes

The typo (`keyy` instead of `key`) will cause a `KeyError` — this simulates a real-world bug you'd hit in production.

---

## Part 7 — Find and read the error in CloudWatch Logs

### Click by click

CloudWatch → **Log groups** → `/aws/lambda/lab16-s3-processor` → newest log stream → find the entry with `[ERROR]`

Look for:

```
[ERROR] KeyError: 'keyy'
Traceback (most recent call last):
  File "/var/task/lambda_function.py", line X, in lambda_handler
    key = record['s3']['object']['keyy']
```

### Screenshot

![lab16 p7 error in cloudwatch](images/lab16-p7-error-in-cloudwatch.png)

### Notes

This is the core debugging skill for Lambda: no server to SSH into, no local console — CloudWatch Logs is the only place to see what actually happened inside an invocation.

---

## Part 8 — Cleanup

### Click by click

1. Lambda → delete `lab16-s3-processor` (this also removes the trigger and S3 invoke permission)
2. S3 → empty and delete `lab16-lambda-trigger-<your-suffix>`
3. CloudWatch → Log groups → delete `/aws/lambda/lab16-s3-processor` (optional, logs stop costing once the function is gone but the group can linger)

### Cleanup checklist

- [x] lab16-s3-processor deleted
- [x] S3 bucket emptied and deleted
- [x] CloudWatch log group deleted

---

## Summary

Built an S3 → Lambda → CloudWatch pipeline. Used the new S3 Account Regional Namespace (instead of the traditional global namespace) for the bucket. Wrote and deployed the working Lambda function, fixed a self-introduced typo bug before testing (used the bucket name instead of the dict key `'name'`), added the S3 trigger, and confirmed successful invocation via CloudWatch Logs (`coffee.jpg` upload). Then deliberately deployed a broken version (typo `keyy` instead of `key`), uploaded `beach.jpg`, and found the resulting `KeyError` with full traceback in CloudWatch Logs — good practice for the core Lambda debugging workflow (no server to SSH into, logs are the only window into what happened).
