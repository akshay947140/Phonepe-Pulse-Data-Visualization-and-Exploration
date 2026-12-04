# Dataset Inspection Report

## aggregated_transaction

- Rows: 3,594 | Columns: 7
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 20

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 3,594 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| trans_type | str | 5 |
| trans_counts | int64 | 3,548 |
| amount | float64 | 3,594 |

## aggregated_user

- Rows: 6,732 | Columns: 7
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 17

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 6,732 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| brand | str | 20 |
| user_counts | int64 | 6,501 |
| percentage | float64 | 6,726 |

## map_transaction

- Rows: 14,636 | Columns: 7
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 20

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 14,636 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| district | str | 723 |
| trans_counts | int64 | 14,566 |
| amount | float64 | 14,636 |

## map_user

- Rows: 14,640 | Columns: 6
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 20

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 14,640 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| district | str | 723 |
| registered_user_counts | int64 | 14,351 |

## top_transaction

- Rows: 5,920 | Columns: 7
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 20

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 5,920 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| district | str | 364 |
| trans_counts | int64 | 5,910 |
| amount | float64 | 5,920 |

## top_user

- Rows: 5,920 | Columns: 6
- Missing values: 0 | Fully duplicated rows: 0
- Years: [2018, 2019, 2020, 2021, 2022] | Quarters: [1, 2, 3, 4] | Year-quarter periods: 20

| Column | Dtype | Unique values |
|---|---|---|
| Unnamed: 0 | int64 | 5,920 |
| states | str | 36 |
| year | int64 | 5 |
| quarter | int64 | 4 |
| district | str | 309 |
| registered_user_counts | int64 | 5,874 |
