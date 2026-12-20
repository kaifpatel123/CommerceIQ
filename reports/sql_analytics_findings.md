# CommerceIQ SQL Analytics Findings

**Dataset:** UCI Online Retail II, loaded into PostgreSQL | **Analysis period:** December 2009–December 9, 2011 | **Currency:** GBP (£)
**Queries:** [`sql/business_analytics.sql`](../sql/business_analytics.sql)

This report documents the results returned by the eight business analytics queries. Revenue is the sum of recorded transaction-line revenue; costs are unavailable, so revenue should not be interpreted as profit. Customer-level results exclude transactions without an identified customer ID.

## 1. Overall Business Performance

**Business question:** What is the overall business performance?

**SQL approach:** Join invoices to invoice items and aggregate distinct invoices, identified customers, stock codes, transaction rows, units, and revenue. Calculate average order value (AOV) as total revenue divided by distinct invoices.

**Actual result:**

| Metric | Result |
|---|---:|
| Orders (distinct invoices) | 40,077 |
| Identified customers | 5,878 |
| Unique products (stock codes) | 4,917 |
| Transaction records | 1,041,670 |
| Units sold | 11,420,305 |
| Revenue | £20,972,594.57 |
| AOV | £523.31 |

**Business interpretation:** The dataset records substantial historical sales volume and a £523.31 average invoice value. AOV is an average and may be influenced by a relatively small number of high-value orders.

**Recommendation:** Track orders, revenue, units, and AOV together over time. Add margin and cost data before using revenue alone to assess business performance.

## 2. Monthly Revenue Trends

**Business question:** How is revenue changing over time? Are there seasonal spikes or unusual fluctuations?

**SQL approach:** Group invoice-item revenue by the month of its original transaction timestamp. Use `LAG` to calculate each month's change relative to the preceding month.

**Actual result:**

- November 2011 was the highest-revenue month: **£1,509,496.33**.
- November was also the strongest month in 2010: **£1,470,272.48**.
- November 2011 revenue was **2.67%** higher year over year and represented **2,769 orders**, compared with **2,747** in November 2010.
- Revenue rose in September–November in both complete years.
- January–November revenue grew **1.80%** year over year, from **£9,041,353.61** in 2010 to **£9,204,145.72** in 2011.
- Across the 25 monthly records, average revenue was **£838,903.78**. February 2011 was the lowest full month at **£523,631.89**.
- December 2011 revenue was **£638,810.68**, but data ends December 9, making it a partial month. Its **57.68%** decline from November is not a like-for-like monthly comparison.
- Month-to-month changes were uneven; for example, revenue rose **50.64%** from February to March 2010.

| Top month by revenue | Revenue | Orders |
|---|---:|---:|
| November 2011 | £1,509,496.33 | 2,769 |
| November 2010 | £1,470,272.48 | 2,747 |
| December 2010 | £1,262,598.79 | 1,559 |
| October 2010 | £1,165,483.91 | 2,301 |
| October 2011 | £1,154,979.30 | 2,040 |

**Business interpretation:** The late-year increase in both observed years suggests a seasonal demand peak, but two years are not enough to establish a reliable long-term pattern. Across comparable January–November periods, revenue increased slightly, but growth was not steady from month to month. The partial December result should not be treated as evidence of a sudden underlying decline.

**Recommendation:** Plan inventory, staffing, and fulfilment capacity ahead of September–November. Compare complete months with equivalent periods in other years, flag partial periods, and investigate large movements before attributing them to a particular cause.

## 3. Top Products by Revenue

**Business question:** Which products generate the most revenue?

**SQL approach:** Join invoice items to the canonical product record, group by stock code and description, sum revenue and quantity, count distinct invoices per product, then sort by revenue and return the top ten.

**Actual result:**

| Rank | Stock code | Description | Units sold | Revenue | Orders |
|---:|---|---|---:|---:|---:|
| 1 | 22423 | REGENCY CAKESTAND 3 TIER | 27,577 | £344,563.25 | 3,918 |
| 2 | M | Manual | 10,050 | £340,716.28 | 784 |
| 3 | DOT | DOTCOM POSTAGE | 1,436 | £322,657.48 | 1,415 |
| 4 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 96,147 | £263,109.67 | 5,365 |
| 5 | 85099B | JUMBO BAG RED RETROSPOT | 98,349 | £183,454.83 | 3,989 |
| 6 | 23843 | PAPER CRAFT, LITTLE BIRDIE | 80,995 | £168,469.60 | 1 |
| 7 | 47566 | PARTY BUNTING | 28,378 | £149,187.05 | 2,674 |
| 8 | 84879 | ASSORTED COLOUR BIRD ORNAMENT | 81,809 | £132,187.92 | 2,807 |
| 9 | POST | POSTAGE | 5,461 | £127,597.42 | 1,851 |
| 10 | 22086 | PAPER CHAIN KIT 50'S CHRISTMAS | 36,581 | £123,141.54 | 2,018 |

**Business interpretation:** REGENCY CAKESTAND 3 TIER is the highest-revenue listed product, while JUMBO BAG RED RETROSPOT has the most units among these ten. PAPER CRAFT, LITTLE BIRDIE's 80,995 units are associated with just one invoice, so the bulk transaction should be checked before inferring typical demand. Manual and postage lines also make this ranking broader than physical merchandise alone.

**Recommendation:** Validate the PAPER CRAFT, LITTLE BIRDIE invoice and its quantity, classify service, postage, and adjustment codes separately, and produce a merchandise-only ranking alongside this inclusive result. For physical products, use both revenue and order/units velocity to plan replenishment and consider cross-selling high-volume products with higher-value items.

## 4. Revenue by Country

**Business question:** Which countries generate the most revenue?

**SQL approach:** Join invoice items to invoices and countries, sum revenue by country, calculate each country's share of total invoice-item revenue, and rank in descending order.

**Actual result — top ten:**

| Rank | Country | Revenue | Share of total |
|---:|---|---:|---:|
| 1 | United Kingdom | £17,870,977.78 | 85.21% |
| 2 | EIRE | £664,431.78 | 3.17% |
| 3 | Netherlands | £554,232.34 | 2.64% |
| 4 | Germany | £431,262.46 | 2.06% |
| 5 | France | £356,944.60 | 1.70% |
| 6 | Australia | £169,968.11 | 0.81% |
| 7 | Spain | £109,178.53 | 0.52% |
| 8 | Switzerland | £101,011.29 | 0.48% |
| 9 | Sweden | £91,903.72 | 0.44% |
| 10 | Denmark | £69,862.19 | 0.33% |

**Business interpretation:** Revenue is highly concentrated in the UK. EIRE, the Netherlands, Germany, and France are the largest secondary markets in this dataset. Revenue share alone does not establish the profitability or growth potential of a market.

**Recommendation:** Protect UK service levels while testing targeted campaigns in established secondary markets. Assess shipping, returns, taxes, and contribution margin before scaling internationally.

## 5. Highest-Value Customers

**Business question:** Who are the highest-value customers?

**SQL approach:** Aggregate revenue, distinct invoice count, and units purchased by identified customer over the dataset period. Rank customers by lifetime revenue; customer-level distribution statistics use the same identified-customer population.

**Actual result — top ten:**

| Rank | Customer ID | Orders | Units purchased | Lifetime revenue |
|---:|---:|---:|---:|---:|
| 1 | 18102 | 145 | 188,340 | £608,821.65 |
| 2 | 14646 | 151 | 367,193 | £528,602.52 |
| 3 | 14156 | 156 | 165,992 | £313,946.37 |
| 4 | 14911 | 398 | 149,987 | £295,972.63 |
| 5 | 17450 | 51 | 84,720 | £246,973.09 |
| 6 | 13694 | 143 | 189,205 | £196,482.81 |
| 7 | 17511 | 60 | 119,656 | £175,603.55 |
| 8 | 16446 | 2 | 80,997 | £168,472.50 |
| 9 | 16684 | 55 | 104,810 | £147,142.77 |
| 10 | 12415 | 28 | 91,447 | £144,458.37 |

The top ten generated **£2,826,476.26**, or **13.48%** of total dataset revenue.

Across all **5,878 identified customers**, historical revenue was **£17,743,429.18**. Median customer revenue was **£898.92**, and median orders per customer was **3**. The top ten represented **15.93%** of identified-customer revenue; their share is **13.48%** when the denominator includes all revenue, including transactions without customer IDs.

**Business interpretation:** A relatively small group of customers contributes a meaningful share of recorded revenue. The top-ten ranking measures spend in this historical dataset; by itself, it does not demonstrate current value, loyalty, or future purchasing.

Customer 16446 generated **£168,472.50** from two orders, an unusually high average of **£84,236.25 per order** that merits transaction-level validation. Customer 14911 had the highest order count among the top ten, with **398 orders** and **£295,972.63** in revenue.

**Recommendation:** Monitor high-value customers with recency and order-frequency measures. Validate unusual large orders and use personalized service or retention tests for valuable segments, measuring results against a control group where practical.

## 6. Repeat Customers

**Business question:** How many customers are repeat customers?

**SQL approach:** Count distinct invoices per identified customer. Define a repeat customer as one with at least two distinct invoices, then calculate their share of identified customers.

**Actual result:** Of **5,878** identified customers, **4,255** were repeat customers, representing **72.39%**. The remaining **1,623** had one distinct invoice in the analysis period.

**Business interpretation:** Most identified customers made multiple purchases during the dataset period. This is a historical repeat-purchase measure, not a measure of present-day retention or the reason customers returned.

**Recommendation:** Track repeat-purchase rate by acquisition cohort and time period. Examine order frequency and recency alongside customer value, then test retention initiatives instead of assuming a causal effect from observed repeat purchases.

## 7. Customers Who Have Not Purchased Recently

**Business question:** Which customers have not purchased recently?

**SQL approach:** Find each identified customer's latest item timestamp and compare it with the dataset's latest transaction date. Define inactive as having no purchase within the preceding 90 days; return both a count and a customer-level detail list.

**Actual result:** As of **December 9, 2011**, **2,989** identified customers met the 90-day inactivity definition, or **50.85%** of the 5,878 identified customers. Average inactivity was **364.72 days** (approximately 365), with a maximum of **738 days**. Their last purchases were **91–738 days** before the analysis date. The detail export contains **1,258** customers with one order and **1,731** with multiple orders; their combined historical lifetime revenue is **£3,468,758.58**.

**Business interpretation:** About half of the identified customers had not purchased for more than 90 days by the dataset's end. The cohort includes both one-time and previous repeat purchasers and may be useful for historical re-engagement analysis. Its lifetime revenue describes past spend, not revenue currently lost or recoverable. Since the dataset ends in 2011, these classifications do not indicate whether customers are active today.

**Recommendation:**

1. For a current customer base, build targeted re-engagement campaigns and personalize messaging using recent, verified purchasing behaviour.
2. Prioritize testing with higher-value customers who previously made repeat purchases; evaluate any discount against margin and a control group.
3. Analyze one-time purchasers separately to understand whether their first-purchase experience or product mix differs from repeat buyers.
4. Recalculate inactivity from current transaction data before taking action; the 2011 cohort should not be treated as currently inactive.

## 8. High-Value Inactive Customers

**Business question:** Which historically valuable customers have not purchased in more than 90 days?

**SQL approach:** Aggregate historical revenue, distinct invoice count, and most recent purchase date per identified customer. Compare each last purchase date with the dataset's latest transaction date (**December 9, 2011**), keep customers with more than 90 days of inactivity, then rank by lifetime revenue and return the top 20.

**Actual result:** The top 20 inactive customers had combined historical revenue of **£608,779.69** across **562 orders**. Their average inactivity was **293.40 days**. The highest-value inactive customer was **12346**, with **£77,556.46** in historical revenue.

| Rank | Customer ID | Last purchase | Days inactive | Orders | Historical revenue |
|---:|---:|---|---:|---:|---:|
| 1 | 12346 | 2011-01-18 | 325 | 12 | £77,556.46 |
| 2 | 16754 | 2010-12-02 | 372 | 29 | £67,502.47 |
| 3 | 17850 | 2010-12-02 | 372 | 155 | £56,600.08 |
| 4 | 13093 | 2011-03-09 | 275 | 55 | £54,943.65 |
| 5 | 15749 | 2011-04-18 | 235 | 3 | £44,534.30 |
| 6 | 15098 | 2011-06-10 | 182 | 3 | £39,916.50 |
| 7 | 13902 | 2010-03-17 | 632 | 5 | £34,095.26 |
| 8 | 13802 | 2011-07-24 | 138 | 19 | £26,259.11 |
| 9 | 12482 | 2010-05-12 | 576 | 29 | £23,691.40 |
| 10 | 14063 | 2010-09-27 | 438 | 9 | £22,710.20 |
| 11 | 15808 | 2011-02-06 | 306 | 21 | £18,409.93 |
| 12 | 13027 | 2011-08-18 | 113 | 19 | £17,335.20 |
| 13 | 13564 | 2011-07-18 | 144 | 37 | £17,249.55 |
| 14 | 16553 | 2011-06-29 | 163 | 33 | £16,644.01 |
| 15 | 16180 | 2011-08-31 | 100 | 13 | £16,249.87 |
| 16 | 12980 | 2011-07-05 | 157 | 21 | £16,245.78 |
| 17 | 15768 | 2011-08-16 | 115 | 34 | £15,601.09 |
| 18 | 18087 | 2011-09-02 | 98 | 17 | £14,761.52 |
| 19 | 17448 | 2010-07-30 | 497 | 46 | £14,556.97 |
| 20 | 15760 | 2010-03-19 | 630 | 2 | £13,916.34 |

**Business interpretation:** This segment contains both high-frequency former buyers—customer 17850 placed 155 orders—and customers with fewer orders but substantial past spend. Customer 13902 is another noteworthy case: £34,095.26 in historical revenue despite 632 days of inactivity. These are historical patterns and do not establish why a customer stopped purchasing or whether they would return.

**Recommendation:**

1. Prioritize a current-data re-engagement test for high-value inactive customers, tailoring outreach to their verified purchase history.
2. Compare offer types and measure incremental orders and margin; do not assume discounts will cause customers to return.
3. Investigate product-category and order-history patterns among previously frequent customers who became inactive.
4. Treat one-time and repeat customers as separate segments when testing retention strategies.

## 9. Customer Retention Segments

**Business question:** How are identified customers distributed by purchase frequency?

**SQL approach:** Count distinct invoices and calculate the first-to-last purchase date span for each identified customer. Classify customers as one-time (1 order), occasional (2–5), regular (6–10), or loyal (11 or more), then aggregate counts, customer shares, and average observed purchase spans.

**Actual result:** The analysis classified **5,878 customers**:

| Segment | Orders per customer | Customers | Share | Average observed purchase span |
|---|---:|---:|---:|---:|
| One-time | 1 | 1,623 | 27.61% | 0 days |
| Occasional | 2–5 | 2,454 | 41.75% | 258.58 days |
| Regular | 6–10 | 925 | 15.74% | 474.37 days |
| Loyal | 11+ | 876 | 14.90% | 609.20 days |
| **Total** | — | **5,878** | **100.00%** | — |

**Business interpretation:** Occasional customers are the largest segment. One-time customers represent 27.61% of the identified base, while regular and loyal customers together account for 30.64%. Purchase span is the elapsed time between first and last observed orders; it is not necessarily the duration of a continuous or currently active relationship.

**Recommendation:** Test follow-up journeys that encourage a second order among one-time customers, and experiment with relevant re-engagement for occasional customers. Protect service quality for regular and loyal customers. Track cohort-level repeat rates and campaign outcomes rather than assuming a segment label predicts future behaviour.

## 10. Top Products by Unit Volume

**Business question:** Which products sell the greatest number of units?

**SQL approach:** Group invoice items by stock code and canonical description, sum quantity and revenue, count distinct invoices per product, then rank by units sold and return the top five.

**Actual result:**

| Rank | Stock code | Product | Units sold | Revenue | Orders |
|---:|---|---|---:|---:|---:|
| 1 | 84077 | WORLD WAR 2 GLIDERS ASSTD DESIGNS | 110,138 | £25,259.90 | 1,019 |
| 2 | 85099B | JUMBO BAG RED RETROSPOT | 98,349 | £183,454.83 | 3,989 |
| 3 | 21212 | PACK OF 72 RETROSPOT CAKE CASES | 96,560 | £52,997.20 | 3,118 |
| 4 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 96,147 | £263,109.67 | 5,365 |
| 5 | 22197 | SMALL POPCORN HOLDER | 89,898 | £80,920.64 | 2,322 |

**Business interpretation:** WORLD WAR 2 GLIDERS ASSTD DESIGNS leads by units but generates much less revenue than the top-revenue products. WHITE HANGING HEART T-LIGHT HOLDER performs strongly on both unit volume and revenue. Unit and revenue rankings therefore answer different inventory and commercial questions.

**Recommendation:** Use unit velocity to plan stock for frequently purchased merchandise, and consider revenue alongside unit volume when prioritizing products. Exclude administrative and postage codes from merchandise-only rankings. Product-level order counts overlap across invoices and must not be summed to infer the business-wide order count.

## Limitations and Assumptions

- The data is historical and ends on December 9, 2011; it should not be used to infer current customer or market status.
- December 2011 is incomplete, so its monthly revenue is not comparable to full months.
- Revenue is transaction revenue; product costs, shipping costs, and margins are unavailable.
- Customer analyses exclude transactions without an identified customer ID.
- The product query groups by canonical product description and stock code; service and adjustment codes can appear in the revenue ranking.
- Repeat means at least two distinct invoices. Inactive means no purchase in the 90 days ending on the latest dataset transaction date.
- High-value inactive customers are the top 20 by historical customer revenue among identified customers whose inactivity exceeds 90 days.
- Retention segment thresholds are one order, 2–5, 6–10, and 11 or more orders; purchase span is the date difference between the first and last observed purchase.
- These are descriptive results. They show association and historical patterns, not causes.
