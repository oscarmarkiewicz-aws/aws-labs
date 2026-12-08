# LAB 14 — SQS Messaging

## Goal

Create an SQS Standard Queue, send a message, poll/receive it, then delete both the message and the queue.

```
Producer → SQS Queue → Consumer (poll) → Delete message → Delete queue
```

---

## Part 1 — Create SQS Standard Queue

### Click by click

Search **SQS** in AWS Console → **Simple Queue Service** → **Create queue**

| Field | Value |
|---|---|
| Type | Standard (default) |
| Name | `lab14-queue` |
| Visibility timeout | default (30 sec) |
| Message retention | default (4 days) |

→ **Create queue**

### Screenshot

![lab14 p1 queue created](images/lab14-p1-queue-created.png)
### Notes

Standard queue = unlimited throughput, best-effort ordering, at-least-once delivery. FIFO would guarantee order but caps at 3000 msg/sec and requires `.fifo` suffix — not needed for this lab.

---

## Part 2 — Send a message

### Click by click

Queues → select `lab14-queue` → **Send and receive messages**

| Field | Value |
|---|---|
| Message body | `Hello from Lab 14` |

→ **Send message**

### Screenshot

![lab14 p2 message sent](images/lab14-p2-message-sent.png)
### Notes

Message body can be plain text or JSON.

---

## Part 3 — Receive and view the message

### Click by click

Same page → **Poll for messages** → click on the message to view details (body, attributes, Receipt Handle)

### Screenshot

![lab14 p3 message received](images/lab14-p3-message-received.png)
### Notes

You can't choose which message to retrieve — SQS returns whatever's available. Receipt Handle is required to delete the message (different from Message ID).

---

## Part 4 — Delete the message

### Click by click

Select the message → **Delete**

### Screenshot

![lab14 p4 message deleted](images/lab14-p4-message-deleted.png)
### Notes

Deleting the message ≠ deleting the queue. This just removes the processed message from the queue.

---

## Part 5 — Cleanup

### Click by click

Queues → select `lab14-queue` → **Delete** → confirm

### Cleanup checklist

- [x] lab14-queue deleted

---

## Summary

Created an SQS Standard queue, sent a message, received it, deleted it, deleted the queue. Confirmed basic SQS mechanics work as expected — but the lab itself felt too shallow to really show why SQS matters in a real architecture. A more realistic follow-up is Lab 14.5, where SQS queues receive messages from an SNS topic.
