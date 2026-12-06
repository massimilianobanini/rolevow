# English companion — BOTTEGHE:0.53

Original source: [culture/BOTTEGHE.md](../culture/BOTTEGHE.md); section BOTTEGHE:0.53; SHA-256 `0ebda2d061b8f7a7a3c0a1701a470e2a6ae26a1396a0de633955a0708591651f`. English translation of original project repertoire, not official game rules. Current adapter/guide and rights boundaries prevail.

## V0.53 — Shops: continuity, choices and relationships

Interdependent economy: record only relevant activities, goods, agreements and dependencies. Each transfer has unique ID, sender, recipient, unit, quantity, agreed price, ownership/custody and date. Delivery transfers quantity once between physical accounts; payment transfers money separately; credit is not cash. Production declares consumed inputs, actual outputs and losses; assume no fixed yield or invent raw materials. Transport may change custody without ownership; do not sum in-transit and warehouse stock. Record causal prerequisites, reject transactions lacking available stock or authority, preserve applied events; errors and conflicts must not update half a transaction. Missed deadline affects dependent orders only if link known; no automatic cascading bankruptcy. Broker: distinguish introduction, mandate, agreement, agreed commission and accrual; no guaranteed outcome, possession of goods or money without authority. Summarize time jumps, retaining open accounts, balances and IDs; no new engine or official mechanic.

| ID | Original seed | Concrete choices |
|---|---|---|
| C53-29 | Flour from mill | Delivery transfers same lot once; check quantities and receipts. |
| C53-30 | Bread for two inns | Insufficient capacity: honor agreed priorities, propose partial deliveries or new dates. |
| C53-31 | Cart in custody | Carter transports others' sacks; records no purchase. |
| C53-32 | Shared olive press | Service converts olives to oil at agreed or observed yield; record residues if relevant. |
| C53-33 | Cellar with borrowed barrels | Barrels remain owner's; return does not erase sold wine. |
| C53-34 | Mule broker | Introduces parties; clarify payer and when commission accrues. |
| C53-35 | Two brokers for one deal | Check mandates and agreements without automatic double commission. |
| C53-36 | Apprentice opens shop | Provides complementary repairs to old master; conflict optional. |
| C53-37 | Tavern debt | Baker has receivable, cannot take from other's till without payment. |
| C53-38 | Harvest delayed | Delay affects dependent orders only, not all village merchants. |
| C53-39 | Disputed receipt | Records disagree; retain discrepancy and block only disputed balance. |
| C53-40 | Replacement supplier | New offer does not cancel old contract; agree changes first. |
