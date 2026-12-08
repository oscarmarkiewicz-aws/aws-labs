# LAB 17 — DynamoDB Table

## Goal

Create a DynamoDB table with a composite primary key, insert items, query them, then delete an item and the table.

```
Create table (Partition Key + Sort Key) → Insert items → Query → Delete item → Delete table
```

---

## Part 1 — Create DynamoDB table

### Click by click

Search **DynamoDB** in AWS Console → **Tables** → **Create table**

| Field          | Value                |
| -------------- | -------------------- |
| Table name     | `lab17-Music`        |
| Partition key  | `Artist` (String)    |
| Sort key       | `SongTitle` (String) |
| Table settings | Default settings     |

→ **Create table**

### Screenshot

![lab17 p1 table created](images/lab17-p1-table-created.png)
### Notes

Partition key spreads data across partitions — pick an attribute with wide, evenly-distributed values. Sort key lets multiple items share the same partition key (e.g. one artist, many songs), stored sorted by sort key.

---

## Part 2 — Insert items

### Click by click

DynamoDB → **Explore items** → select `lab17-Music` → **Create item**

Add 3 items, one at a time:

| Artist     | SongTitle     | Album (extra attribute)   |
| ---------- | ------------- | ------------------------- |
| Pink Floyd | Time          | The Dark Side of the Moon |
| Pink Floyd | Breathe       | The Dark Side of the Moon |
| Daft Punk  | One More Time | Discovery                 |

→ **Create item** (x3)

### Screenshot

![lab17 p2 items inserted](images/lab17-p2-items-inserted.png)
### Notes

Adding an extra attribute like `Album` shows DynamoDB's schema-less nature — items in the same table don't need identical attributes.

---

## Part 3 — Query items

### Click by click

DynamoDB → Explore items → `lab17-Music` → switch from **Scan** to **Query**

| Field | Value |
|---|---|
| Partition key value | `Pink Floyd` |

→ **Run**

Should return both Pink Floyd items (`Time`, `Breathe`), sorted by `SongTitle`.

### Screenshot

![lab17 p3 query results](images/lab17-p3-query-results.png)

### Notes

Query = fetch by partition key (fast, efficient, uses index). Scan = read the entire table then filter (slow, expensive on large tables) — avoid Scan in production

---

## Part 4 — Cleanup

### What I did

![lab17 p4 table deleted](images/lab17-p4-table-deleted.png)
### Click by click

DynamoDB → Tables → select `lab17-Music` → **Delete** → type the table name to confirm → **Delete**

### Cleanup checklist

- [x] lab17-Music table deleted

---

## Summary

Created a DynamoDB table (`lab17-Music`) with a composite primary key (Artist as partition key, SongTitle as sort key). Explored two ways to insert items: manual one-at-a-time via Explore Items. Ran a Query filtered by partition key (Pink Floyd) — got both matching items back sorted by SongTitle, 100% efficiency since it hit the partition key directly instead of scanning the whole table. Deleted the table to clean up. Straightforward lab overall — the main learning value was the Query vs Scan distinction and understanding partition key + sort key as the core building block of a DynamoDB schema.
