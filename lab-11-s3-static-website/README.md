# LAB 11 — S3 Static Website Hosting

## Goal

Host a static website directly from an S3 bucket, configure the bucket policy for public read access, and test a CORS scenario with a second bucket serving cross-origin assets.

```
Browser → S3 static website endpoint → index.html served directly from the bucket
```

> ⚠️ This bucket is the origin used in Lab 13 (CloudFront) — do not delete it until Lab 13 is done.

---

## Part 1 — Create bucket and upload website files

### What I did

Created a bucket and uploaded `index.html`

### Click by click

S3 → **Create bucket**

| Field               | Value                                           |
| ------------------- | ----------------------------------------------- |
| Bucket name         | `lab11-static-website-oscaroskiaws`             |
| Block Public Access | uncheck **all 4** (required for public website) |

→ Acknowledge the warning about public access → **Create bucket**

Upload files:

Bucket → **Upload** → select `index.html` → **Upload**

### Screenshot

![lab11 part1 bucket and files](images/lab11-part1-bucket-and-files.png)

### Notes

Static website hosting requires the bucket (or at least the objects) to be publicly readable — this is one of the few legitimate cases where disabling Block Public Access is expected, not a mistake.

---

## Part 2 — Enable static website hosting

### What I did

Turned on the static website hosting feature and set the index document.

### Click by click

Bucket → **Properties** tab → scroll to **Static website hosting** → **Edit**

| Field                  | Value                   |
| ---------------------- | ----------------------- |
| Static website hosting | Enable                  |
| Hosting type           | Host a static website   |
| Index document         | `index.html`            |

→ **Save changes**

Note the **Bucket website endpoint**:
```
http://lab11-static-website-oscaroskiaws.s3-website.eu-west-3.amazonaws.com
```

### Screenshot
![lab11 part2 static hosting enabled](images/lab11-part2-static-hosting-enabled.png)

### Notes

This endpoint is different from a normal S3 object URL — it serves HTML directly to a browser rather than as a downloadable file, and understands `index.html` conventions like a real web server.

---

## Part 3 — Add bucket policy for public read

### What I did

Added a bucket policy allowing anyone to read objects, since Block Public Access alone doesn't grant access.

### Click by click

Bucket → **Permissions** tab → **Bucket policy** → **Edit**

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
    }
  ]
}
```

→ **Save changes**

### Screenshot

![lab11 part3 bucket policy](images/lab11-part3-bucket-policy.png)

### Notes

Disabling Block Public Access only *allows* a public policy to be attached — it doesn't grant access by itself. Without this policy the site still returns 403, even with public access unblocked.

---

## Part 4 — Test the website

### What I did

Opened the bucket website endpoint in the browser to confirm `index.html` loads.

### Click by click

Copy the **Bucket website endpoint** from Part 2, open it in browser:

```
http://lab11-static-website-oscaroskiaws.s3-website.eu-west-3.amazonaws.com
```

### Screenshot

![lab11 part4 website live](images/lab11-part4-website-live.png)

### Notes

If you get 403: check Block Public Access is off and the bucket policy is saved correctly. If you get a blank/connection error: double check you're using the **website endpoint**, not the regular S3 object URL (they look similar but behave differently).

---

## Part 5 — CORS test with a second bucket (optional)

### What I did

Created a second bucket with an image/asset, added a CORS configuration, and fetched it cross-origin from the website in the first bucket.

### Click by click

Create second bucket `lab11-assets-oscaroskiaws`, disable Block Public Access, add the same public-read bucket policy, upload an image (e.g. `logo.png`).

Bucket (assets) → **Permissions** → **CORS** → **Edit**

```json
[
  {
    "AllowedOrigins": ["http://lab11-static-website-oscaroskiaws.s3-website.eu-west-3.amazonaws.com"],
    "AllowedMethods": ["GET"],
    "AllowedHeaders": ["*"]
  }
]
```

→ **Save changes**

In `index.html` on the website bucket, add an `<img>` tag or `fetch()` call pointing at the asset bucket's object URL, re-upload `index.html`, reload the site.

### Screenshot

![lab11 part5 cors test](images/lab11-part5-cors-test.png)

### Notes

CORS is enforced by the **browser**, not by S3 — without the right `AllowedOrigins` entry, the browser blocks the cross-origin request in JavaScript console even though the file itself is publicly reachable by direct URL.

---

## Summary

Hosted a static website directly from S3 using the website endpoint, configured a bucket policy for public read access, and tested a CORS scenario where a second bucket served an asset cross-origin. This bucket carries forward as the origin for the CloudFront distribution in Lab 13.
