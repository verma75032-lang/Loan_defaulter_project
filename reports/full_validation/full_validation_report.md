# Full LendingClub validation

Source: [Kaggle accepted loans](https://www.kaggle.com/datasets/wordsforthewise/lending-club). SHA-256: `55c16f75120f897683f02e7aabcf080d0e4a20c4832feb1d592cfa941bd62a2d`.

The file contains 2,260,701 rows. 1,345,310 have an exact status of Fully Paid or Charged Off. Among these, 268,559 were charged off (20.0%).
33 rows have an unparsed issue date and 33 have an unparsed term. Other statuses, including Default and policy-exception labels, are excluded to match the starter definition. The status inventory is in all_statuses.csv.

## Comparison with the starter sample

| Metric | Starter sample | Full resolved | Seasoned resolved |
|---|---:|---:|---:|
| Grade A | 4.8% | 6.0% (n=235,090) | 5.7% (n=38,665) |
| Grade E | 39.5% | 38.5% (n=93,650) | 28.4% (n=15,102) |
| 36 months | 14.6% | 16.0% (n=1,020,743) | 12.4% (n=172,988) |
| 60 months | 34.4% | 32.4% (n=324,567) | 25.2% (n=54,969) |
| Debt consolidation | 22.5% | 21.1% (n=780,321) | 16.4% (n=130,121) |

Seasoned resolved loans were issued by December 2013. This conservative cutoff gives both 36- and 60-month terms time to reach their scheduled end by December 2018. It is a sensitivity check, and unresolved loans remain excluded.

## Grade-standardized term comparison

* all_resolved: grades B, C, D, E, 19.9% for 36 months and 27.0% for 60 months (7.0 percentage points).
* seasoned_2013: grades B, C, D, E, 15.0% for 36 months and 21.0% for 60 months (6.0 percentage points).

Grades B through E match the starter comparison and must have at least 20 loans in each term. Rates are weighted by the pooled grade distribution in each cohort. This accounts for grade mix alone.

## Numeric comparisons

* Median loan_amnt: 12,000.00 USD Fully Paid, 14,350.00 USD Charged Off.
* Median int_rate: 12.23 % Fully Paid, 15.05 % Charged Off.
* Median annual_inc: 65,000.00 USD Fully Paid, 60,000.00 USD Charged Off.
* Median fico_range_low: 690.00 points Fully Paid, 680.00 points Charged Off.

The starter sample's median income was USD 65,000 for Fully Paid and USD 67,000 for Charged Off. The full resolved data reverses that ordering. The loan amount and interest rate differences retain their direction.

## Interpretation

The full resolved file supports the starter's higher charged-off share for grade E than grade A and for 60-month loans than 36-month loans. The grade-standardized gap is smaller than the raw gap. Debt consolidation remains a large group. The resolved-only measure is subject to selection and loan maturity. The seasoned comparison uses earlier vintages, which may differ from later lending. Grade standardization does not account for other borrower characteristics or origination year. These descriptive results do not establish causation or justify underwriting changes on their own.
