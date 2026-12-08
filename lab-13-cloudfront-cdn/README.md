# LAB 13 — CloudFront CDN

## Goal

Put a CloudFront distribution in front of the S3 static website bucket from Lab 11. In the current console, CloudFront sets up Origin Access Control (OAC) automatically and adds a new statement to the S3 bucket policy — but it does **not** remove the old public-read policy from Lab 11. That has to be done manually (Part 2), or the bucket stays publicly readable alongside the new CloudFront access.

```
Browser → CloudFront edge location → (cache miss) → S3 bucket (Lab 11) → cached at edge → served to next user
```

> ⚠️ Requires Lab 11 to be done first — this lab uses that bucket as the origin.

---

## Part 1 — Create the CloudFront distribution

### What I did

Created a distribution using the Lab 11 bucket as origin, letting CloudFront configure OAC and the bucket policy automatically via the recommended settings.

### Click by click

CloudFront → **Create distribution** — the wizard has 5 steps: **Choose a plan → Get started → Specify origin → Enable security → Review and create**

**Step 1 — Choose a plan:** select **Pay-as-you-go** (or Free plan, either works for this lab) → **Next**

**Step 2 — Get started:** enter Distribution name `lab13-cloudfront` → choose **Single website or app** → **Next**

**Step 3 — Specify origin:**

| Field | Value |
| --- | --- |
| Origin type | Amazon S3 |
| S3 origin | **Browse S3** → select `lab11-static-website-<your-suffix>` |
| Settings | Use recommended origin settings + Use recommended cache settings |

You'll get a warning about the bucket having static website hosting enabled, suggesting the website endpoint — **ignore it, keep the REST endpoint** (`bucket.s3.region.amazonaws.com`). OAC doesn't work with the S3 website-hosting endpoint at all.

→ **Next**

**Step 4 — Enable security:** Security protections → **None** (skip WAF for this lab) → **Next**

**Step 5 — Review and create:** check the **Origin** section — it should show a blue banner: *"Because you granted CloudFront access to your origin, CloudFront can write and update S3 bucket policies that restrict access to your S3 origin to CloudFront"* and **Grant CloudFront access to origin: Yes** — this confirms OAC + bucket policy are being set up automatically.

→ **Create distribution**

### Screenshot

![lab13 part1 distribution created](images/lab13-part1-distribution-created.png)

### Notes

"Use recommended origin settings" is what actually configures OAC in the background — there's no separate "Origin access control" dropdown to fill in anymore, CloudFront just does it. CloudFront also **adds** a new statement to the S3 bucket policy at this step (AWS confirms this officially: *"CloudFront does not remove existing permissions"*) — so the old public-read policy from Lab 11 is still sitting there afterward, side by side with the new one. Part 2 covers removing it manually.

---

## Part 2 — Remove the old public-read statement from the bucket policy

### What I did

Checked the bucket policy after distribution creation, confirmed CloudFront had added its own statement without removing the old public-read one from Lab 11, then manually deleted the old statement so the bucket is only reachable through CloudFront.

### Click by click

S3 → `lab11-static-website-<your-suffix>` → **Permissions** → **Bucket policy** → **Edit**

You'll see **two** statements in the JSON:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::lab11-static-website-<your-suffix>/*"
    },
    {
      "Sid": "AllowCloudFrontServicePrincipal",
      "Effect": "Allow",
      "Principal": {
        "Service": "cloudfront.amazonaws.com"
      },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::lab11-static-website-<your-suffix>/*",
      "Condition": {
        "StringEquals": {
          "AWS:SourceArn": "arn:aws:cloudfront::<ACCOUNT_ID>:distribution/<DISTRIBUTION_ID>"
        }
      }
    }
  ]
}
```

**Delete the first statement** (the `PublicReadGetObject` one, including its trailing comma), leaving only `AllowCloudFrontServicePrincipal` → **Save changes**

Then go to **Permissions** → **Block public access** → **Edit** → check all 4 boxes → **Save changes** (safe now that the public statement is gone).

### Screenshot

![lab13 part2 bucket policy locked down](images/lab13-part2-bucket-policy-locked-down.png)

### Notes

This is the one manual step CloudFront doesn't do for you — it only ever *adds* access, never removes it, even when the added statement makes the old one redundant. Confirmed in AWS documrntation: *"CloudFront does not remove existing permissions."* Skipping this step means the bucket stays fully public via the old S3 website endpoint, defeating the point of adding CloudFront + OAC.

---

## Part 3 — Test via CloudFront

### What I did

Waited for the distribution to deploy, then tested the site through the CloudFront domain name.

### Click by click

CloudFront → distribution → wait until **Last modified** shows a date/time instead of "Deploying" (a few minutes)

Copy the **Distribution domain name**, open in browser:

```
https://<DISTRIBUTION_ID>.cloudfront.net --> https://<CLOUDFRONT_DOMAIN>/
```

Confirm `index.html` loads.

Also try the old S3 website endpoint from Lab 11 directly — it should now fail (403), proving the bucket is locked down.

### Screenshot

![lab13 part3 cloudfront live](images/lab13-part3-cloudfront-live.png)

![lab13 part3 direct s3 blocked](images/lab13-part3-direct-s3-blocked.png)

### Notes

Same content, but now only reachable through CloudFront, with HTTPS, caching, and edge distribution on top.

---

## Part 4 — Test cache invalidation

### What I did

Changed `index.html`, re-uploaded it to S3, confirmed CloudFront still served the old cached version, then created an invalidation and confirmed the update appeared.

### Click by click

Edit `index.html` locally, change some visible text → upload to S3 (overwrite)

Refresh the CloudFront URL — likely still shows the **old** version (cached)

CloudFront → distribution → **Invalidations** tab → **Create invalidation**

```
/index.html
```

→ **Create invalidation** → wait for status **Completed**

Refresh the CloudFront URL again — should now show the updated content.

### Screenshot

![lab13 part4 invalidation test1](images/lab13-part4-invalidation-test1.png)
![lab13 part4 invalidation test 2](images/lab13-part4-invalidation-test-2.png)

### Notes

CloudFront doesn't know content changed until either the TTL expires or you force it with an invalidation.

---

## Part 5 — Cleanup

### What I did

Removed the distribution, the auto-created OAC, and the bucket from Lab 11.

### Click by click

1. CloudFront → distribution → **Disable** → wait until disabled → **Delete**
2. CloudFront → **Origin access** (left menu) → delete the OAC that was auto-created for this distribution
3. S3 → empty and delete `lab11-static-website-<your-suffix>` (now safe, Lab 13 is done)

### Cleanup checklist

- [x] CloudFront distribution disabled and deleted
- [x] Auto-created OAC deleted
- [x] lab11-static-website bucket emptied and deleted

---

## Summary

Put CloudFront in front of the S3 static website bucket from Lab 11. In the current console, choosing "Use recommended origin settings" during distribution creation automatically configures OAC and adds a CloudFront-scoped statement to the S3 bucket policy — but it doesn't remove the old public-read statement from Lab 11, so that had to be deleted manually to actually lock the bucket down. Verified the site is only reachable through CloudFront, and tested cache invalidation after updating the content.
