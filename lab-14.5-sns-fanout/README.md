# LAB 14.5 — SNS Fan-Out to SQS

## Goal

Publish a message once to an SNS topic and have it fan-out automatically to multiple SQS queues — each queue gets its own copy, independently.

```
Publisher → SNS Topic → fan-out → SQS Queue A (inventory)
                                → SQS Queue B (notifications)
```

---

## Part 1 — Create two SQS queues

### Click by click

SQS Console → **Create queue** (repeat twice)

| Field | Queue A                | Queue B                    |
| ----- | ---------------------- | -------------------------- |
| Type  | Standard               | Standard                   |
| Name  | `lab145InventoryQueue` | `lab145NotificationsQueue` |

→ **Create queue** (x2)

### Screenshot

![lab14.5 p1 queues created](images/lab14.5-p1-queues-created.png)
### Notes

Both queues stay on default settings — this lab is about the fan-out pattern, not queue tuning.

---

## Part 2 — Create SNS topic

### Click by click

Search **SNS** in AWS Console → **Topics** → **Create topic**

| Field | Value               |
| ----- | ------------------- |
| Type  | Standard            |
| Name  | `lab145OrderEvents` |

→ **Create topic**

### Screenshot

![lab14.5 p2 topic created](images/lab14.5-p2-topic-created.png)
### Notes

Standard topic = best-effort ordering, higher throughput. FIFO topic would only be needed if strict ordering + exactly-once delivery mattered (and would require FIFO queues too).

---

## Part 3 — Subscribe both queues to the topic

### Click by click

Easiest path — from the **SQS console**:

SQS → select first `lab14.5-inventory-queue` and then `lab14.5-notifications-queue` (checkboxes) → **Queue Actions** (or **Subscribe to SNS topic** button) → choose `lab14.5-order-events` → **Subscribe**

### Screenshot

![lab14.5 p3 queues subscribed](images/lab14.5-p3-queues-subscribed.png)
### Notes

Doing it from the SQS console (instead of SNS console) automatically sets the required SQS access policy allowing SNS to send messages — no manual permission editing needed.

---

## Part 4 — Publish a test message

### Click by click

SNS → Topics → select `lab14.5-order-events` → **Publish message**

| Field        | Value                                         |
| ------------ | --------------------------------------------- |
| Subject      | `Test order`                                  |
| Message body | `{"order_id": "ORD-001", "status": "placed"}` |

→ **Publish message**

### Screenshot

![lab14.5 p4 message published](images/lab14.5-p4-message-published.png)
### Notes

---

## Part 5 — Verify fan-out on both queues

### Click by click

SQS → select `lab14.5-inventory-queue` → **Send and receive messages** → **Poll for messages** → confirm the message appears

Repeat for `lab14.5-notifications-queue`

### Screenshot

![lab14.5 p5 fanout verified](images/lab14.5-p5-fanout-verified.png)
### Notes

Both queues should show the same message content — this confirms the fan-out worked. By default the message arrives wrapped in an SNS envelope (MessageId, TopicArn, Message field) unless Raw Message Delivery is enabled on the subscription.

---

## Part 6 — Cleanup

### Click by click

1. SNS → Topics → delete `lab14.5-order-events` (this also removes its subscriptions)
2. SQS → delete `lab14.5-inventory-queue`
3. SQS → delete `lab14.5-notifications-queue`

### Cleanup checklist

- [x] SNS topic deleted
- [x] lab14.5-inventory-queue deleted
- [x] lab14.5-notifications-queue deleted

---

## Summary

Created two SQS queues and one SNS Standard topic, subscribed both queues to the topic from the SQS console (which also sets the queue access policy for SNS), published one test message and confirmed that each queue received its own copy — the fan-out pattern. Deleted the topic and both queues afterwards.
