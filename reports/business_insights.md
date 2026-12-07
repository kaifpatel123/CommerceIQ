# CommerceIQ — Business Insights Report

**Project:** E-commerce Business Intelligence Platform  
**Dataset:** UCI Online Retail II  
**Analysis Period:** December 2009 – December 2011  
**Prepared by:** Kaif Patel

---

## 1. Executive Summary

This report presents business insights from the exploratory analysis of the Online Retail II dataset.

The objective is to understand sales performance, customer purchasing behaviour, product performance, and geographical revenue distribution.

The analysis indicates that revenue is growing overall, with strong seasonal peaks during the final quarter. Sales are highly dependent on the United Kingdom, while a relatively small group of high-value customers contributes substantially to total revenue.

## 2. Sales Performance Analysis

**Observation:**  
November 2011 is the highest-revenue month in the monthly revenue analysis. Revenue shows a generally increasing trend across the analysis period, with recurring final-quarter peaks and noticeable declines following major seasonal periods.

**Business Insight:**  
The business experiences strong demand toward the end of each year, particularly in October and November. This pattern likely reflects increased holiday shopping, although the dataset alone cannot prove causation.

There are unusual month-to-month fluctuations. January and some other periods show sharp declines, potentially representing post-holiday slowdowns or changes in transaction availability.

**Business Recommendation:**  
Increase inventory, staffing, promotional activity, and logistics capacity before the October–November peak period. Improve demand forecasting using historical monthly seasonality and monitor whether decreases are caused by genuine low demand or incomplete data.

## 3. Product Performance Analysis

**Observation:**  
The analysis identifies **WORLD WAR 2 GLIDERS ASSTD DESIGNS** as the highest-volume product, with 110,138 units sold. It is followed by:

- WHITE HANGING HEART T-LIGHT HOLDER — 96,683 units
- ASSORTED COLOUR BIRD ORNAMENT — 81,809 units
- PAPER CRAFT, LITTLE BIRDIE — 80,995 units
- JUMBO BAG RED RETROSPOT — 79,279 units
- MEDIUM CERAMIC TOP STORAGE JAR — 78,033 units
- BROCADE RING PURSE — 71,430 units
- PACK OF 60 PINK PAISLEY CAKE CASES — 56,794 units
- 60 TEATIME FAIRY CAKE CASES — 54,716 units
- SMALL POPCORN HOLDER — 49,948 units

The notebook also visualizes the top ten products by revenue, but the exact revenue values were not printed in the text output.

**Business Insight:**  
High-volume products are not necessarily the same as the highest-revenue products because revenue also depends on unit price and product mix. The highest-revenue products should therefore be managed separately from the highest-volume products.

**Business Recommendation:**  
Maintain high availability for fast-moving products, especially seasonal gift and decoration items. Protect stock for high-revenue products and use frequently purchased products for cross-selling and bundle promotions.

## 4. Geographical Sales Analysis

**Observation:**  
The United Kingdom generates the largest share of revenue. The other leading markets are primarily European countries, including EIRE, the Netherlands, Germany, France, Australia, Switzerland, Sweden, Spain, and Belgium.

**Business Insight:**  
Revenue is highly concentrated in the UK, making the business more exposed to domestic-market changes. International sales provide a diversified growth opportunity, particularly in countries with substantial repeat revenue.

**Business Recommendation:**  
Protect domestic market share through targeted campaigns and reliable fulfilment. Prioritize international growth in the strongest secondary markets, beginning with Europe and then evaluating logistics costs and customer demand in additional countries.

## 5. Customer Behaviour Analysis

**Observation:**  
The customer spending distribution is right-skewed, indicating that most customers spend relatively small amounts while a smaller group generates high revenue.

The highest-spending customer is customer **18102**, with **£608,821.65** in revenue. The top ten customers are:

| Customer ID | Total Revenue |
|---|---:|
| 18102 | £608,821.65 |
| 14646 | £528,602.52 |
| 14156 | £313,946.37 |
| 14911 | £295,972.63 |
| 17450 | £246,973.09 |
| 13694 | £196,482.81 |
| 17511 | £175,603.55 |
| 16446 | £168,472.50 |
| 16684 | £147,142.77 |
| 12415 | £144,458.37 |

**Business Insight:**  
The top ten customers contributed approximately £2.83 million, representing around 13.5% of total revenue. Revenue is therefore influenced by valuable customer groups but is not dependent entirely on a single customer.

**Business Recommendation:**  
Create a priority-retention programme for high-value customers. Use targeted promotions, account management, and loyalty benefits to improve retention while developing lower-spending customer segments through personalized recommendations.

## 6. Key Business Findings

| Area | Key Finding | Business Impact |
|---|---|---|
| Sales | November 2011 had the strongest monthly revenue, with recurring final-quarter peaks. | Improved inventory and campaign planning could capture substantial seasonal demand. |
| Products | A small set of gift, decoration, and novelty products generate high sales volumes. | Strong product availability and cross-selling can improve basket value and revenue. |
| Geography | The UK is the dominant market, with Europe forming the strongest secondary market group. | International expansion can reduce dependence on one country. |
| Customers | The top ten customers contribute approximately 13.5% of total revenue. | High-value customer retention is important, but revenue is distributed across thousands of customers. |

## 7. Limitations

- The dataset represents historical transactions and may not reflect current market conditions.
- Revenue is calculated using quantity × unit price; product costs are unavailable, so profit cannot be calculated.
- Customer-level analysis excludes transactions without customer IDs.
- Some month-to-month changes may be affected by incomplete periods or historical transaction availability.
- Correlation does not establish causation.
- The notebook visualizes several country and product rankings but does not print every exact underlying value.

## 8. Next Steps

- Design a PostgreSQL database for structured transaction storage.
- Perform advanced SQL business analytics.
- Apply RFM analysis and K-means customer segmentation.
- Perform market basket analysis.
- Develop revenue forecasting models.
- Build an interactive Power BI dashboard.