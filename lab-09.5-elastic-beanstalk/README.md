# LAB 09.5 — Elastic Beanstalk

## Goal

Deploy a sample web application using Elastic Beanstalk, inspect the resources it creates automatically under the hood (EC2, ALB, ASG, Security Groups), deploy a new application version, perform a rollback, and clean up.

```
Beanstalk = you give it code → it builds EC2 + ALB + ASG + SG for you automatically (PaaS)
```

---

## Part 1 — Create Beanstalk application and environment

### What I did

Created a new Elastic Beanstalk application with a Web server environment running the sample app.

### Click by click

Search **Elastic Beanstalk** in AWS Console → **Create application**

**Step 1 — Configure environment:**

| Field | Value |
| --- | --- |
| Environment tier | Web server environment |
| Application name | `lab095-app` |
| Environment name | `lab095-env` (auto-filled) |
| Platform | Node.js (latest) |
| Application code | Sample application |
| Presets | Single instance (free tier eligible) |

→ **Next**

**Step 2 — Configure service access:**

| Field | Value |
| --- | --- |
| Service role | Create and use new service role |
| EC2 instance profile | create new / select existing with `AWSElasticBeanstalkWebTier` |

→ **Next** → skip optional steps (**Skip to review**) → **Submit**

Wait ~5 minutes until environment health = **Ok** (green).

### Screenshot

![lab095 part1 env ok](images/lab095-part1-env-ok.png)

### Notes

Web server environment = HTTP app for users. Worker environment = background jobs from SQS queue. "Single instance" preset skips the load balancer to stay in free tier — the "High availability" preset would create an ALB + ASG with min 2 instances.

---

## Part 2 — Open the application

### What I did

Opened the environment URL and verified the sample app is running.

### Click by click

Elastic Beanstalk → Environments → `lab095-env` → copy **Domain** (`<EB_DOMAIN>`)

Open in browser → the sample "Congratulations" page should load.

### Screenshot

![lab095 part2 sample app](images/lab095-part2-sample-app.png)

### Notes

The domain is managed by AWS — no Route 53 setup needed for this lab. In production you would point your own domain to it with a Route 53 Alias/CNAME record.

---

## Part 3 — Inspect what Beanstalk created under the hood

### What I did

Checked every resource Beanstalk created automatically — this is the core of the lab: Beanstalk is not magic, it's the same building blocks as before.

### Click by click

Open each console and find the resources tagged with the environment name:

**EC2 instance:**
EC2 → Instances → look for instance named `lab095-env`
→ check: instance type, AMI, Security Group, IAM role

**Security Groups:**
EC2 → Security Groups → find SG with `lab095` in the name
→ check inbound rules (HTTP 80)

**Auto Scaling Group:**
EC2 → Auto Scaling Groups → find ASG with `lab095` in the name
→ check: min / desired / max values, Launch Configuration/Template

**CloudFormation (bonus):**
CloudFormation → Stacks → find stack `awseb-...`
→ Events - check Latest deployment timeline - its cool

### Screenshot

![lab095 part3 services](images/lab095-part3-services.png)

![lab095 part3 cloudformation](images/lab095-part3-cloudformation.png)

### Notes

Beanstalk uses CloudFormation under the hood — the stack contains every resource it created. Even with "Single instance" preset, an ASG exists (min 1 / max 1) so a failed instance gets replaced automatically. With "High availability" preset there would also be an ALB in EC2 → Load Balancers.

---

## Part 4 — Deploy a new application version

### What I did

Created a small ZIP with a modified app and deployed it as version 2, then verified the change in the browser.

### Click by click

Create a minimal Node.js app locally — folder with 2 files:

**app.js:**

```javascript
const http = require('http');
const server = http.createServer((req, res) => {
  res.writeHead(200, {'Content-Type': 'text/html'});
  res.end('<h1>Hello from Lab 09.5 - version 2</h1>');
});
server.listen(process.env.PORT || 8080);
```

**package.json:**

```json
{
  "name": "lab095-app",
  "version": "2.0.0",
  "scripts": {
    "start": "node app.js"
  }
}
```

ZIP both files

Then deploy:

Elastic Beanstalk → Environments → `lab095-env` → **Upload and deploy**

| Field | Value |
| --- | --- |
| Upload application | select your ZIP |
| Version label | `v2` |

→ **Deploy**

Wait until health = Ok → refresh the environment URL in browser → should show "Hello from Lab 09.5 - version 2".

### Screenshot

![lab095 part4 upload deploy](images/lab095-part4-upload-deploy.png)

![lab095 part4 v2 browser](images/lab095-part4-v2-browser.png)

### Notes

Every deployed ZIP becomes an application version stored in Beanstalk (backed by S3). Files must be at the ZIP root — a nested folder is the most common deploy mistake.

---

## Part 5 — Rollback to previous version

### What I did

Deployed version 2 of the app, then rolled back to version 1.

### Click by click

Elastic Beanstalk → Applications → `lab095-app` → **Application versions**

→ select the first version ()
→ **Actions** → **Deploy**
→ choose environment `lab095-env` → **Deploy**

Wait until health = Ok → refresh browser → sample app page is back.

### Screenshot

![lab095 part5 versions list](images/lab095-part5-versions-list.png)
![lab095 part5 rollback done](images/lab095-part5-rollback-done.png)

### Notes

Sample app from environment creation is not saved as an Application Version — only uploaded versions show up on the list. Needed a real version 2 first before rollback made sense.

---

## Part 6 — Cleanup

### What I did

Terminated the environment and deleted the application.

### Click by click

1. Elastic Beanstalk → Environments → `lab095-env` → **Actions** → **Terminate environment** → type env name to confirm
2. Wait until terminated (~5 min) — Beanstalk deletes EC2, ASG, SG via CloudFormation
3. Elastic Beanstalk → Applications → `lab095-app` → **Actions** → **Delete application**
4. Verify: EC2 → Instances → no running `lab095` instances
5. Verify: CloudFormation → stack `awseb-...` deleted
6. S3 → Beanstalk created a bucket `elasticbeanstalk-eu-west-3-...` — it stays. Optional: empty and delete it (must remove bucket policy first: bucket → Permissions → Bucket policy → Delete)

### Cleanup checklist

- [x] lab095-env terminated
- [x] lab095-app deleted
- [x] No running EC2 instances left
- [x] CloudFormation stack gone

---

## Summary

Deployed a web app with Elastic Beanstalk and confirmed it's not magic — under the hood it created the same building blocks I built manually before: EC2, Security Groups, ASG (via CloudFormation). Deployed a new version with a ZIP upload and rolled back with one click. Beanstalk = same architecture, zero manual assembly — you manage the code, AWS manages the infrastructure.
