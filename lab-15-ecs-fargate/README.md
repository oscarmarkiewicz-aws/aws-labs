# LAB 15 — ECS Fargate: Deploy Nginx

## Goal

Deploy a containerized nginx web server on ECS using the Fargate launch type (serverless — no EC2 instances to manage), and access it through its public IP.

```
ECS Cluster → Task Definition (nginx image) → Service (runs the task) → Public IP → Browser
```

---

## Part 1 — Create Security Group for the task

### Click by click

EC2 → Security Groups → **Create security group**

| Field       | Value                             |
| ----------- | --------------------------------- |
| Name        | `lab15-ecs-sg`                    |
| Description | `Allow HTTP for ECS Fargate task` |
| VPC         | default VPC                       |

Inbound rules:

| Type | Protocol | Port | Source |
|---|---|---|---|
| HTTP | TCP | 80 | 0.0.0.0/0 |

→ **Create security group**

### Screenshot

![lab15 p1 sg created](images/lab15-p1-sg-created.png)
### Notes

Fargate tasks get their own ENI (awsvpc network mode) — the SG attaches directly to the task, same as it would to an EC2 instance.

---

## Part 2 — Create ECS Cluster

### Click by click

Search **ECS** in AWS Console → **Clusters** → **Create cluster**

| Field | Value |
|---|---|
| Cluster name | `lab15-cluster` |
| Infrastructure | AWS Fargate (serverless) |

→ **Create**

### Screenshot

![lab15 p2 cluster created](images/lab15-p2-cluster-created.png)
### Notes

Fargate infrastructure = no EC2 instances to provision or patch — AWS manages the underlying compute.

---

## Part 3 — Create Task Definition

### Click by click

ECS → **Task definitions** → **Create new task definition**

| Field           | Value              |
| --------------- | ------------------ |
| Family name     | `lab15-nginx-task` |
| Launch type     | AWS Fargate        |
| OS/Architecture | Linux/X86_64       |
| CPU             | 0.5 vCPU           |
| Memory          | 1 GB               |

Container:

| Field        | Value                      |
| ------------ | -------------------------- |
| Name         | `nginx-container`          |
| Image URI    | `nginx:latest`             |
| Port mapping | 80 (container port) → HTTP |

→ **Create**

### Screenshot

![lab15 p3 task definition created](images/lab15-p3-task-definition-created.png)
### Notes

A task definition is just a template — it doesn't run anything by itself. The Service (Part 4) is what actually launches it.

---

## Part 4 — Create Service (run the task)

### Click by click

ECS → Clusters → `lab15-cluster` → **Services** tab → **Create**

| Field                  | Value                 |
| ---------------------- | --------------------- |
| Application type       | Service               |
| Task definition family | `lab15-nginx-task`    |
| Service name           | `lab15-nginx-service` |
| Desired tasks          | 1                     |
| VPC                    | default VPC           |
| Subnets                | public subnets        |
| Security group         | `lab15-ecs-sg`        |
| Public IP              | Turned on             |

→ **Create**

### Screenshot

![lab15 p4 service created](images/lab15-p4-service-created.png)

![lab15 p4 task done](images/lab15-p4-task-done.png)

### Notes

"Public IP: Turned on" is required — otherwise the task only gets a private IP and you can't reach it from your browser.

---

## Part 5 — Test in browser

### Click by click

ECS → Clusters → `lab15-cluster` → Tasks → click the running task → **Networking** section → copy **Public IP**

Open in browser:

```
http://<PUBLIC_IP>
```

Should show the default nginx welcome page.

### Screenshot

![lab15 p5 nginx browser test](images/lab15-p5-nginx-browser-test.png)
### Notes

---

## Part 6 — Cleanup

### Click by click

1. ECS → Clusters → `lab15-cluster` → Services → select `lab15-nginx-service` → **Delete** (set desired count to 0 first if prompted)
2. ECS → Clusters → delete `lab15-cluster`
3. ECS → Task definitions → `lab15-nginx-task` → **Deregister** (optional, doesn't cost anything if left)
4. EC2 → Security Groups → delete `lab15-ecs-sg`

### Cleanup checklist

- [x] lab15-nginx-service deleted
- [x] lab15-cluster deleted
- [x] lab15-nginx-task deregistered
- [x] lab15-ecs-sg deleted

---

## Summary

Deployed a containerized nginx web server on ECS with the Fargate launch type: created a Security Group, a Fargate cluster, a task definition with the `nginx:latest` image and a service running one task with a public IP. Opened the task's public IP in the browser and got the nginx welcome page — no EC2 instances to provision or patch. Deleted the service, cluster, task definition and Security Group afterwards.
