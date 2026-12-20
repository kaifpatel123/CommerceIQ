# CommerceIQ — Business Insights Report

**Project:** E-commerce Business Intelligence Platform  
**Dataset:** UCI Online Retail II (cleaned transaction data)
**Analysis period:** December 2009 – December 2011
**Prepared by:** Kaif Patel

## 1. Executive Summary

The cleaned dataset contains £20.97 million in recorded revenue across 40,077 distinct invoices. Revenue is concentrated in the United Kingdom (85.21%). November was the strongest month in both complete years, 2010 and 2011, suggesting a late-year peak; two years alone do not establish durable seasonality. Comparing the like-for-like January–November periods, revenue increased by 1.80% from 2010 to 2011. December 2011 is incomplete, so full-year comparisons would be misleading.

Customer spend is strongly right-skewed. The top ten customers account for 13.48% of total dataset revenue, or 15.93% of revenue associated with identified customers; median customer revenue is £898.92. Product rankings differ by measure: the highest-revenue item is REGENCY CAKESTAND 3 TIER, while WORLD WAR 2 GLIDERS ASSTD DESIGNS has the highest number of units sold.

## 2. Overall Business KPIs

| KPI | Result |
|---|---:|
| Total revenue | £20,972,594.57 |
| Distinct orders (invoice IDs) | 40,077 |
| Unique customers | 5,878 |
| Total units sold | 11,420,305 |
| Unique products (stock codes) | 4,917 |
| Average order value (revenue / distinct invoices) | £523.31 |
| Cleaned transaction rows | 1,041,670 |

Invoice IDs are loaded as strings to preserve identifier semantics and avoid mixed-type inference. The order count and average order value here are calculated using that corrected loading approach.

## 3. Sales Performance and Monthly Trends

### Observation

November 2011 had the highest monthly revenue at **£1,509,496.33 across 2,769 orders**, 2.67% above November 2010 (£1,470,272.48 across 2,747 orders). Revenue rises markedly in September–November in both observed years, suggesting a possible seasonal pattern; two years are not enough to establish a reliable long-term trend. January–November revenue grew 1.80% year over year, from £9,041,353.61 in 2010 to £9,204,145.72 in 2011. Across 25 monthly records, average revenue was £838,903.78; February 2011 was the lowest full month at £523,631.89.

Month-to-month revenue fluctuates. January–February generally falls after the year-end peak, while September–November rises. December 2011 revenue is only £638,810.68 through December 9; it is a partial month and should not be compared directly with complete months or years.

### Monthly revenue by year

| Month | 2009 (£) | 2010 (£) | 2011 (£) |
|---|---:|---:|---:|
| January | — | 652,708.50 | 691,364.56 |
| February | — | 553,339.74 | 523,631.89 |
| March | — | 833,570.13 | 717,639.36 |
| April | — | 681,528.99 | 537,808.62 |
| May | — | 659,858.86 | 770,536.02 |
| June | — | 752,270.14 | 761,739.90 |
| July | — | 650,712.94 | 719,221.19 |
| August | — | 697,274.91 | 759,138.38 |
| September | — | 924,333.01 | 1,058,590.17 |
| October | — | 1,165,483.91 | 1,154,979.30 |
| November | — | 1,470,272.48 | 1,509,496.33 |
| December | 825,685.76 | 1,262,598.79 | 638,810.68* |

*\*December 2011 ends on December 9 in the data.*

![Monthly revenue trend](figures/monthly_revenue.png)

### Business insight and recommendation

The repeated September–November lift suggests predictable seasonal demand, not steady growth in every month. Plan purchasing, staffing, promotion, and fulfilment capacity ahead of this period. Forecast and compare only complete periods; separately flag partial-month results and investigate sharp monthly changes before attributing them to customer behaviour or marketing.

## 4. Product Performance

### Top 10 products by revenue

| Rank | Stock code | Product description | Units sold | Revenue | Orders |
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

### Top 5 products by quantity sold

| Rank | Stock code | Product description | Units | Revenue | Orders |
|---:|---|---|---:|---:|---:|
| 1 | 84077 | WORLD WAR 2 GLIDERS ASSTD DESIGNS | 110,138 | £25,259.90 | 1,019 |
| 2 | 85099B | JUMBO BAG RED RETROSPOT | 98,349 | £183,454.83 | 3,989 |
| 3 | 21212 | PACK OF 72 RETROSPOT CAKE CASES | 96,560 | £52,997.20 | 3,118 |
| 4 | 85123A | WHITE HANGING HEART T-LIGHT HOLDER | 96,147 | £263,109.67 | 5,365 |
| 5 | 22197 | SMALL POPCORN HOLDER | 89,898 | £80,920.64 | 2,322 |

![Top products by revenue](figures/top_products_revenue.png)

### Business insight and recommendation

Revenue and unit rankings are not interchangeable. WORLD WAR 2 GLIDERS ASSTD DESIGNS leads by unit volume but generated £25,259.90 in revenue, while WHITE HANGING HEART T-LIGHT HOLDER ranks highly in both measures. The top-revenue list also includes “Manual” and postage entries, which may represent adjustments or service charges rather than stocked merchandise. PAPER CRAFT, LITTLE BIRDIE's 80,995 units are recorded on one invoice and should be validated as a potential bulk transaction. Separate merchandise from service/adjustment lines before making inventory decisions. Keep proven high-volume items available, review stock levels for seasonal products, and test bundles or cross-sells that pair popular products with higher-value items.

## 5. Geographical Revenue

Revenue share is calculated against total dataset revenue (£20,972,594.57).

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

![Top countries by revenue](figures/top_countries_revenue.png)

### Business insight and recommendation

The UK dominates revenue, creating material dependence on one market. EIRE, the Netherlands, Germany, and France are the largest secondary markets in this analysis. Protect UK service levels while testing targeted campaigns in established international markets. Evaluate shipping, returns, taxes, and margin before scaling; revenue alone does not establish market profitability.

## 6. Customer Spending

Customer revenue is the sum of recorded revenue by non-missing customer ID. There are 5,878 identified customers.

| Distribution statistic | Customer revenue |
|---|---:|
| Median | £898.92 |
| Mean | £3,018.62 |
| 75th percentile | £2,307.09 |
| 90th percentile | £5,595.37 |
| 95th percentile | £9,535.34 |
| 99th percentile | £29,730.42 |
| Maximum | £608,821.65 |

Total historical revenue for identified customers was **£17,743,429.18**. Median orders per customer was **3**. The ten highest-revenue customers contributed **£2,826,476.26**, or **15.93%** of identified-customer revenue. This is **13.48%** of total dataset revenue when transactions with missing customer IDs are included in the denominator.

| Rank | Customer ID | Revenue |
|---:|---:|---:|
| 1 | 18102 | £608,821.65 |
| 2 | 14646 | £528,602.52 |
| 3 | 14156 | £313,946.37 |
| 4 | 14911 | £295,972.63 |
| 5 | 17450 | £246,973.09 |
| 6 | 13694 | £196,482.81 |
| 7 | 17511 | £175,603.55 |
| 8 | 16446 | £168,472.50 |
| 9 | 16684 | £147,142.77 |
| 10 | 12415 | £144,458.37 |

![Customer revenue distribution](figures/customer_revenue_distribution.png)

### Business insight and recommendation

The mean is much higher than the median, and the maximum is substantially above the 99th percentile: customer spending is highly right-skewed. Customer 16446 generated £168,472.50 from two orders, an unusually high average of £84,236.25 per order that warrants transaction-level validation. Customer 14911 placed 398 orders and generated £295,972.63. The top ten contribute a meaningful share, but their revenue share alone does not demonstrate retention, loyalty, or repeat purchasing. Identify repeat buyers through order-frequency and recency analysis, then use proportionate retention offers for valuable segments without neglecting broader customer growth.

### Customer purchase-frequency segments

| Segment | Orders per customer | Customers | Share | Average observed purchase span |
|---|---:|---:|---:|---:|
| One-time | 1 | 1,623 | 27.61% | 0 days |
| Occasional | 2–5 | 2,454 | 41.75% | 258.58 days |
| Regular | 6–10 | 925 | 15.74% | 474.37 days |
| Loyal | 11+ | 876 | 14.90% | 609.20 days |
| **Total** | — | **5,878** | **100.00%** | — |

![Customer distribution by purchase frequency](figures/customer_purchase_frequency.png)

Occasional customers are the largest segment. One-time customers represent 27.61% of identified customers, while regular and loyal customers together account for 30.64%. Purchase span is the elapsed time between a customer's first and last observed orders; it does not necessarily indicate a continuous or currently active relationship. Encourage a second purchase among one-time customers, test relevant re-engagement for occasional customers, and protect the experience of regular and loyal customers.

### K-means RFM clusters (K=3, provisional)

The notebook models Recency, `log1p(Frequency)`, and `log1p(Monetary)` after standard scaling. Cluster names below are post-hoc business interpretations; numeric cluster IDs are model labels. Monetary values are GBP.

| Cluster | Interpreted segment | Customers | Share | Avg. recency (days) | Avg. frequency | Avg. monetary | Median monetary |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | At-Risk Customers | 1,837 | 31.25% | 473.79 | 1.79 | £565.95 | £330.77 |
| 1 | High-Value Loyal Customers | 1,689 | 28.73% | 58.00 | 15.88 | £8,691.03 | £4,006.06 |
| 2 | Regular Customers | 2,352 | 40.01% | 92.80 | 2.92 | £860.81 | £725.80 |
| **Total** | — | **5,878** | **100.00%** | — | — | — | — |

Cluster shares are rounded independently; the displayed percentages sum to 99.99%.

![Customer distribution by K-means cluster](figures/customer_distribution_k3.png)

#### RFM scatter plot observations

The plots use the original Recency, Frequency, and Monetary columns for stakeholder readability, not the standardized values used by K-means. The Monetary axis is logarithmic on both plots; Frequency is also logarithmic in the second plot. The vertical bands in the Frequency plot are expected because invoice counts are discrete; a logarithmic axis compresses their spacing but does not make them continuous.

![Recency versus Monetary by customer cluster](figures/recency_vs_monetary.png)

![Frequency versus Monetary by customer cluster](figures/frequency_vs_monetary.png)

- High-Value Loyal Customers are generally more recent and higher-spending, with higher frequency.
- At-Risk Customers are concentrated at higher recency and tend toward lower frequency and spend.
- Regular Customers overlap with At-Risk Customers in places; behavioural clusters are not perfectly separated.
- Extreme spend values are not automatically errors. Review underlying transactions before treating them as data-quality problems.

**Model evaluation:**

| Evaluation | K=2 | K=3 |
|---|---:|---:|
| Silhouette score | **0.4186** | 0.4010 |
| WCSS / inertia | 8,879.20 | 5,715.49 |
| Customer segments | 2 | 3 |
| Business use | Broad | More specific profiles |

The model uses K-means with **random state 42**, **StandardScaler**, and `log1p` transforms on Frequency and Monetary. K=2 achieved the higher silhouette score; the difference is **0.0176**. K=3 is retained as a **provisional business choice** because its three profiles support distinct strategies, not because it had the best statistical separation. WCSS decreases as clusters are added, so interpret it with the elbow curve rather than as standalone evidence.

**Business interpretation and strategy:**

- **Cluster 1 — High-Value Loyal Customers:** Offer VIP benefits, early access, and personalized recommendations. Avoid unnecessary discounts that could reduce margins.
- **Cluster 2 — Regular Customers:** Encourage repeat purchases with complementary-product recommendations, bundles, and personalized marketing.
- **Cluster 0 — At-Risk Customers:** Consider reactivation messages, targeted comeback offers, and recommendations based on prior purchases; track whether customers return. Since the dataset ends in 2011, refresh customer status before acting on this historic segment.

**Recommendation:** Treat K=3 as a useful starting segmentation, then test stability across random seeds and time periods and measure campaign outcomes. The notebook's K=2 silhouette result remains the stronger statistical separation and should be reported alongside the business rationale for K=3.

## 7. Actionable Recommendations

1. **Prepare for the seasonal peak:** Set inventory and fulfilment plans ahead of September–November using the repeated monthly pattern; monitor stock-outs, delivery performance, and campaign results.
2. **Improve product-level planning:** Separate merchandise from postage and manual adjustment lines, then prioritize replenishment using both revenue and unit velocity.
3. **Diversify geography carefully:** Test localized promotions and delivery improvements in the strongest non-UK markets; evaluate contribution margin and fulfilment costs before expanding.
4. **Build customer lifecycle analysis:** Add repeat-order frequency, recency, and cohort reporting before claiming retention; design and measure targeted loyalty experiments.
5. **Improve revenue monitoring:** Compare complete months year over year and flag partial periods, invoice-data changes, or unusually large monthly movements for investigation.

## 8. Limitations and Assumptions

- The dataset is historical (December 2009–December 2011) and may not represent current demand.
- Revenue uses the cleaned dataset's `revenue` values, calculated from transaction quantity and unit price; costs are unavailable, so profit and margin cannot be inferred.
- Invoice identifiers are treated as strings. Distinct string invoice IDs are used for order count and average order value.
- December 2011 is partial (data through December 9); comparisons involving that month are not like-for-like.
- Customer summaries exclude records with missing customer IDs. Revenue concentration does not prove customer retention or repeat purchasing.
- K-means segments use the historical RFM snapshot and are descriptive; cluster labels do not establish causes or current customer status.
- Top product and country rankings are descriptive. “Manual” and postage lines require classification before merchandise-specific conclusions.
- Observed seasonal patterns and correlations do not prove causes. Holidays, campaigns, inventory availability, and other factors may contribute.
- The analysis does not adjust for inflation, prices, product costs, shipping expenses, or changes in the customer base.

## 9. PostgreSQL Database Validation

The cleaned Online Retail II dataset was successfully imported into PostgreSQL using a relational database structure.

| Validation metric | Result |
|---|---:|
| Total transaction records | 1,041,670 |
| Unique invoices | 40,077 |
| Unique customers | 5,878 |
| Unique products | 4,917 |
| Countries represented | 43 |
| Total revenue | £20,972,594.57 |

The unique invoice count was independently verified using Pandas and PostgreSQL; both returned **40,077** invoices. The database uses five relational tables: `customers`, `countries`, `products`, `invoices`, and `invoice_items`. Revenue, quantity, all 25 monthly revenue totals, and referential integrity checks also matched during validation. See [the detailed database validation report](./database_validation.md).

## 10. Next Steps

- Design a PostgreSQL schema for structured transaction storage.
- Extend the analysis with SQL metrics, RFM segmentation, and cohort/repeat-purchase analysis.
- Perform market basket analysis and revenue forecasting.
- Build an interactive Power BI dashboard with partial-period and data-quality indicators.
