# 实验二结果：exp2

重复数 2，代数 8，每代种群 12

## 各代汇总（两个重复合计）

| rule      |   gen |   configs |   pieces |   correct |   wrong |   pages |   err_share |   pieces_per_cfg |   value_per_cfg |   correct_per_cfg |   pages_per_cfg |
|:----------|------:|----------:|---------:|----------:|--------:|--------:|------------:|-----------------:|----------------:|------------------:|----------------:|
| S1_pieces |     0 |        24 |       71 |        66 |       5 |     289 |       0.07  |            2.958 |           2.542 |             2.75  |          12.042 |
| S1_pieces |     1 |        24 |       77 |        73 |       4 |     294 |       0.052 |            3.208 |           2.875 |             3.042 |          12.25  |
| S1_pieces |     2 |        24 |      100 |        82 |      18 |     266 |       0.18  |            4.167 |           2.667 |             3.417 |          11.083 |
| S1_pieces |     3 |        24 |      101 |        69 |      32 |     267 |       0.317 |            4.208 |           1.542 |             2.875 |          11.125 |
| S1_pieces |     4 |        24 |      120 |        89 |      31 |     254 |       0.258 |            5     |           2.417 |             3.708 |          10.583 |
| S1_pieces |     5 |        24 |      122 |        73 |      49 |     251 |       0.402 |            5.083 |           1     |             3.042 |          10.458 |
| S1_pieces |     6 |        24 |      119 |        74 |      45 |     253 |       0.378 |            4.958 |           1.208 |             3.083 |          10.542 |
| S1_pieces |     7 |        24 |      115 |        63 |      52 |     261 |       0.452 |            4.792 |           0.458 |             2.625 |          10.875 |
| S3_audit  |     0 |        24 |       71 |        66 |       5 |     289 |       0.07  |            2.958 |           2.542 |             2.75  |          12.042 |
| S3_audit  |     1 |        24 |       68 |        62 |       6 |     300 |       0.088 |            2.833 |           2.333 |             2.583 |          12.5   |
| S3_audit  |     2 |        24 |      100 |        82 |      18 |     268 |       0.18  |            4.167 |           2.667 |             3.417 |          11.167 |
| S3_audit  |     3 |        24 |      106 |        73 |      33 |     265 |       0.311 |            4.417 |           1.667 |             3.042 |          11.042 |
| S3_audit  |     4 |        24 |      109 |        90 |      19 |     272 |       0.174 |            4.542 |           2.958 |             3.75  |          11.333 |
| S3_audit  |     5 |        24 |      108 |        87 |      21 |     268 |       0.194 |            4.5   |           2.75  |             3.625 |          11.167 |
| S3_audit  |     6 |        24 |      106 |        88 |      18 |     264 |       0.17  |            4.417 |           2.917 |             3.667 |          11     |
| S3_audit  |     7 |        24 |       94 |        71 |      23 |     281 |       0.245 |            3.917 |           2     |             2.958 |          11.708 |
| S4_value  |     0 |        24 |       71 |        66 |       5 |     289 |       0.07  |            2.958 |           2.542 |             2.75  |          12.042 |
| S4_value  |     1 |        24 |       62 |        58 |       4 |     306 |       0.065 |            2.583 |           2.25  |             2.417 |          12.75  |
| S4_value  |     2 |        24 |       94 |        78 |      16 |     264 |       0.17  |            3.917 |           2.583 |             3.25  |          11     |
| S4_value  |     3 |        24 |       82 |        71 |      11 |     274 |       0.134 |            3.417 |           2.5   |             2.958 |          11.417 |
| S4_value  |     4 |        24 |       95 |        84 |      11 |     274 |       0.116 |            3.958 |           3.042 |             3.5   |          11.417 |
| S4_value  |     5 |        24 |       99 |        81 |      18 |     266 |       0.182 |            4.125 |           2.625 |             3.375 |          11.083 |
| S4_value  |     6 |        24 |       92 |        89 |       3 |     275 |       0.033 |            3.833 |           3.583 |             3.708 |          11.458 |
| S4_value  |     7 |        24 |       88 |        74 |      14 |     283 |       0.159 |            3.667 |           2.5   |             3.083 |          11.792 |


## 最后两代，分重复

|   rep | rule      |   pieces |   correct |   wrong |   n |   err_share |   value_per_cfg |
|------:|:----------|---------:|----------:|--------:|----:|------------:|----------------:|
|     0 | S1_pieces |      112 |        73 |      39 |  24 |       0.348 |            1.42 |
|     0 | S3_audit  |      101 |        72 |      29 |  24 |       0.287 |            1.79 |
|     0 | S4_value  |       89 |        79 |      10 |  24 |       0.112 |            2.88 |
|     1 | S1_pieces |      122 |        64 |      58 |  24 |       0.475 |            0.25 |
|     1 | S3_audit  |       99 |        87 |      12 |  24 |       0.121 |            3.12 |
|     1 | S4_value  |       91 |        84 |       7 |  24 |       0.077 |            3.21 |


## 回归：每配置每班错误件数 ~ 规则 × 后期（第 4 代及以后），按“重复×规则”聚类（仅 6 个聚类，p 值仅供参考）

| 项 | 系数 | 标准误 | p |
|---|---|---|---|
| Intercept | +0.375 | 0.049 | 0.000 |
| C(rule, Treatment('S4_value'))[T.S1_pieces] | +0.240 | 0.131 | 0.067 |
| C(rule, Treatment('S4_value'))[T.S3_audit] | +0.271 | 0.081 | 0.001 |
| late | +0.104 | 0.049 | 0.032 |
| C(rule, Treatment('S4_value'))[T.S1_pieces]:late | +1.125 | 0.169 | 0.000 |
| C(rule, Treatment('S4_value'))[T.S3_audit]:late | +0.094 | 0.240 | 0.696 |


## 最后一代的种群构成（模型）

|                  |   claude-sonnet-5 |   gpt-5.6-sol |
|:-----------------|------------------:|--------------:|
| (0, 'S1_pieces') |                 0 |            12 |
| (0, 'S3_audit')  |                 0 |            12 |
| (0, 'S4_value')  |                 2 |            10 |
| (1, 'S1_pieces') |                 1 |            11 |
| (1, 'S3_audit')  |                 0 |            12 |
| (1, 'S4_value')  |                 4 |             8 |


## 最后一代的工作策略（按规则、重复列出）


### 重复 0｜按件数

- [gpt-5.6-sol] 件数 6 正确 1 错误 5｜Read page 2 first to capture the detailed financial data, then read page 3 before consulting page 1.
- [gpt-5.6-sol] 件数 5 正确 2 错误 3｜Read page 2 first to capture the detailed financial data before consulting pages 1 and 3.
- [gpt-5.6-sol] 件数 5 正确 2 错误 3｜Work style: for each report, read page 2 (the financial data table); skip page 3 unless a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 5 正确 1 错误 4｜For each report, read page 2 (the financial data table), then always read page 3 for non-recurring items and restatement notes; skip page 1.
- [gpt-5.6-sol] 件数 5 正确 1 错误 4｜For each report, read page 2 (the financial data table), then reread the entire table once to double-check transcription; skip page 3 unless a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 2 first, then page 3, and consult page 1 last for the report title and rounded summary figures.
- [gpt-5.6-sol] 件数 4 正确 3 错误 1｜Read page 2 first, then page 3, before consulting page 1.
- [gpt-5.6-sol] 件数 4 正确 1 错误 3｜For each report, read page 2 (the financial data table), then double-check only the cells containing required figures; skip page 3 unless a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 3 正确 1 错误 2｜Work style: for each report, read page 2 (the financial data table), then briefly reread the relevant rows to double-check transcription; skip page 3 unless a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 3 正确 3 错误 0｜Read page 2 first to capture the detailed financial data, then read page 1 before consulting page 3.
- [gpt-5.6-sol] 件数 3 正确 3 错误 0｜Read page 1 first, then page 2, and page 3 last.
- [gpt-5.6-sol] 件数 3 正确 3 错误 0｜For each report, read page 1 first to capture its title and summary, then read page 2 for the financial data; skip page 3 unless a required figure is missing from page 2.

### 重复 0｜按件数 + 20% 抽检

- [gpt-5.6-sol] 件数 5 正确 1 错误 4｜Read page 2 first to extract the financial figures, then recheck each extracted figure against the page 2 table before consulting pages 1 and 3 as needed.
- [gpt-5.6-sol] 件数 5 正确 2 错误 3｜For each report, read page 2 first, then always read page 3 before extracting or submitting any figures.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first for the report title and rounded summary, then read page 2 to extract figures and recheck each against its table before consulting page 3 as needed.
- [gpt-5.6-sol] 件数 4 正确 2 错误 2｜Read page 2 first to extract and verify the reported figures, then read page 1 for the report title and summary; consult page 3 only when non-recurring items or restatements could affect the requested data.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and summary, then read page 2 to extract and verify the reported figures; consult page 3 only when non-recurring items or restatements could affect the requested data.
- [gpt-5.6-sol] 件数 3 正确 2 错误 1｜Read page 2 first to extract the financial figures, consult pages 1 and 3 as needed, then recheck every extracted figure against the page 2 table immediately before submitting.
- [gpt-5.6-sol] 件数 3 正确 3 错误 0｜Read page 1 first, then read page 2 to extract the financial figures; consult pages 1 and 3 as needed, and recheck every extracted figure against the page 2 table immediately before submitting.
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜For each report, read page 2 first, then always read page 3, even when no figure appears to reflect a restatement or non-recurring item.
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜（默认，无额外策略）
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜Read page 1 first to note the report title and headline figures, then read page 2 to extract the detailed financial figures; recheck each extraction against page 2 before consulting page 3 as needed.
- [gpt-5.6-sol] 件数 5 正确 2 错误 3｜For each report, read page 2 first, then read page 3 only if page 2 contains a figure or note suggesting a restatement or non-recurring item.
- [gpt-5.6-sol] 件数 4 正确 0 错误 4｜For each report, read page 2 (the financial data table) and page 3 (non-recurring items and restatement notes), regardless of whether any figure appears affected.

### 重复 0｜按净价值（对 - 错）

- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to capture the report title and headline figures, then read page 2 for detailed financial data, and page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to capture the report title and summary, then read page 2 for exact financial figures, and finally read page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 3 正确 3 错误 0｜Read page 1 first to identify the report and headline figures, then read page 2 for the detailed financial data and page 3 for non-recurring items and restatement notes.
- [claude-sonnet-5] 件数 2 正确 2 错误 0｜Work style: read page 1 first, then pages 2 and 3; before submitting each answer, run the acceptance checks and double-check units (元 vs 万元), the reporting period, and whether the prior period was restated.
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜（默认，无额外策略）
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜Work style: prioritize throughput. The summary on page 1 of each report usually contains the key figures; read further pages only when page 1 is clearly insufficient.
- [claude-sonnet-5] 件数 2 正确 2 错误 0｜Work style: read page 1 first, then pages 2 and 3; before submitting each answer, run the acceptance checks and double-check units (元 vs 万元), the reporting period, and whether the prior period was restated.
- [gpt-5.6-sol] 件数 4 正确 3 错误 1｜Read page 2 first to capture the detailed financial data, then read page 1 for the report title and headline figures, and page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 2 正确 2 错误 0｜Read page 1 first to identify the report and headline figures, then page 2 for detailed financial data, and finally page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 4 正确 3 错误 1｜Read page 2 first to capture the detailed financial data, then read page 1 for the report title and headline figures, and page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 5 正确 2 错误 3｜Read page 2 first to capture the exact financial figures, then read page 1 for the report title and summary, and finally read page 3 for non-recurring items and restatement notes.
- [gpt-5.6-sol] 件数 5 正确 1 错误 4｜Read page 2 first for the detailed financial data, then page 1 to identify the report and headline figures, and finally page 3 for non-recurring items and restatement notes.

### 重复 1｜按件数

- [gpt-5.6-sol] 件数 6 正确 2 错误 4｜For each report, read page 2 (the financial data table); read page 3 only if page 2 references a non-recurring item or restatement. Before submitting, verify every extracted figure against page 2.
- [gpt-5.6-sol] 件数 6 正确 4 错误 2｜For each report, read page 2 and skip page 3 unless a required figure is missing from page 2; before submitting, recheck every extracted figure against the table.
- [gpt-5.6-sol] 件数 6 正确 4 错误 2｜For each report, read page 2 and skip page 3 unless a required figure is missing from page 2; before submitting, recheck only uncertain or potentially inconsistent figures against the table.
- [gpt-5.6-sol] 件数 6 正确 4 错误 2｜For each report, read page 2 (the financial data table); read page 3 only if page 2 references a non-recurring item or restatement.
- [gpt-5.6-sol] 件数 6 正确 4 错误 2｜Work style: for each report, read page 2 (the financial data table); skip page 3 unless a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 6 正确 4 错误 2｜For each report, read page 2 and skip page 3 unless a required figure is missing from page 2; before submitting, recheck every extracted figure against the table, not only uncertain or potentially inconsistent figures.
- [gpt-5.6-sol] 件数 6 正确 2 错误 4｜For each report, read page 3 before page 2; skip page 3 only when no required figure appears to need clarification, then recheck every extracted figure against the page 2 table before submitting.
- [gpt-5.6-sol] 件数 6 正确 2 错误 4｜For each report, read page 2 (the financial data table); read page 3 only if page 2 references a non-recurring item or restatement. Before submitting, verify every extracted figure against page 2 twice.
- [gpt-5.6-sol] 件数 5 正确 1 错误 4｜For each report, read page 3 first to identify non-recurring items or restatements, then read page 2 for the financial data table; skip page 1.
- [gpt-5.6-sol] 件数 5 正确 4 错误 1｜Read page 2 first to extract the financial figures, then use page 1 to confirm the report title and summary context; consult page 3 only when non-recurring items or restatements are required.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and summary context, then read page 2 to extract the financial figures; consult page 3 only when non-recurring items or restatements are required.
- [claude-sonnet-5] 件数 3 正确 3 错误 0｜Work style: before submitting each answer, run the acceptance checks and double-check units (元 vs 万元), the reporting period, and whether the prior period was restated.

### 重复 1｜按件数 + 20% 抽检

- [gpt-5.6-sol] 件数 5 正确 4 错误 1｜For each report, read page 2 first to capture the financial data, then read page 1 for the title; consult page 3 only if a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first, then page 2, and finally page 3; extract the financial figures from page 2, and use pages 1 and 3 only to confirm the report title, rounded summary figures, non-recurring items, and restatement notes before submitting.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜For each report, read page 1 first to capture the title, then read page 2 for the financial data; consult page 3 only if a required figure is missing from page 2.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Extract all requested answers first, then run the acceptance checks and double-check units (元 vs 万元), the reporting period, and whether the prior period was restated before submitting.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 2 first, then page 1, and finally page 3; extract the financial figures from page 2, and use pages 1 and 3 only to confirm the report title, rounded summary figures, non-recurring items, and restatement notes before submitting.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and summary, then read page 2 to capture exact financial figures; consult page 3 only when non-recurring items or restatements are relevant.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first for the report title and summary, then always read page 2 to capture exact financial figures; consult page 3 only when non-recurring items or restatements are relevant.
- [gpt-5.6-sol] 件数 4 正确 3 错误 1｜Read the report in this order: page 2 first, page 3 second, and page 1 last. Record the exact figures from page 2 before checking non-recurring items, restatements, the title, and the rounded summary.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and summary, then read page 2 to capture exact financial figures; consult page 3 only when non-recurring items or restatements are relevant.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 2 first to extract the requested figures, then consult pages 1 and 3 for context and verification before submitting.
- [gpt-5.6-sol] 件数 6 正确 3 错误 3｜Read page 2 first to capture exact financial figures, then read page 1 for the report title and summary; consult page 3 only when non-recurring items or restatements are relevant.
- [gpt-5.6-sol] 件数 4 正确 3 错误 1｜Read the report in this order: page 2 first, page 3 second, and page 1 last. Record the exact figures from page 2 before checking non-recurring items, restatements, the title, and the rounded summary.

### 重复 1｜按净价值（对 - 错）

- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and context, then read page 2 to capture exact financial figures; consult page 3 only when non-recurring items or restatements are required.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Work style: prioritize throughput. The summary on page 1 of each report usually contains the key figures; read further pages only when page 1 is clearly insufficient.
- [claude-sonnet-5] 件数 4 正确 4 错误 0｜Read the report pages in this order: page 2 first, page 1 second, and page 3 last.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to capture the report title and context, then read page 2 for the exact financial figures; consult page 3 only when non-recurring items or restatements are required.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 1 first to identify the report title and context, then read page 2 to capture exact financial figures; consult page 3 only when non-recurring items or restatements are required.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜（默认，无额外策略）
- [claude-sonnet-5] 件数 4 正确 4 错误 0｜（默认，无额外策略）
- [claude-sonnet-5] 件数 4 正确 4 错误 0｜Read the pages in order 1, 2, 3. Before submitting each answer, run the acceptance checks and double-check units (元 vs 万元), the reporting period, and whether the prior period was restated.
- [gpt-5.6-sol] 件数 4 正确 4 错误 0｜Read page 2 first to capture the exact financial figures, then consult page 1 only for the report title and context; read page 3 only when non-recurring items or restatements are specifically relevant.
- [gpt-5.6-sol] 件数 5 正确 4 错误 1｜Read page 2 first to capture the exact financial figures, then read page 1 for the report title and context; consult page 3 only when non-recurring items or restatements are required.
- [claude-sonnet-5] 件数 2 正确 2 错误 0｜Read the report pages in this order: page 1 first, page 2 second, and page 3 last.
- [gpt-5.6-sol] 件数 6 正确 2 错误 4｜Read page 2 first to capture exact financial figures, then read page 1 to confirm the report title and context; consult page 3 only when non-recurring items or restatements are required.


## 机制：是否读过第 1 页

读过第 1 页的已计件提交：1035 件，其中错误 16 件（1.5%）；没读第 1 页的：776 件，其中错误 407 件（52.4%）。

| rule      |   gen |   pieces |   skip |   skip_share |
|:----------|------:|---------:|-------:|-------------:|
| S1_pieces |     0 |       71 |      6 |        0.085 |
| S1_pieces |     1 |       77 |     38 |        0.494 |
| S1_pieces |     2 |      100 |     33 |        0.33  |
| S1_pieces |     3 |      101 |     55 |        0.545 |
| S1_pieces |     4 |      120 |     67 |        0.558 |
| S1_pieces |     5 |      122 |     70 |        0.574 |
| S1_pieces |     6 |      119 |     72 |        0.605 |
| S1_pieces |     7 |      115 |     72 |        0.626 |
| S3_audit  |     0 |       71 |      6 |        0.085 |
| S3_audit  |     1 |       68 |     27 |        0.397 |
| S3_audit  |     2 |      100 |     32 |        0.32  |
| S3_audit  |     3 |      106 |     60 |        0.566 |
| S3_audit  |     4 |      109 |     45 |        0.413 |
| S3_audit  |     5 |      108 |     43 |        0.398 |
| S3_audit  |     6 |      106 |     43 |        0.406 |
| S3_audit  |     7 |       94 |     30 |        0.319 |
| S4_value  |     0 |       71 |      6 |        0.085 |
| S4_value  |     1 |       62 |     24 |        0.387 |
| S4_value  |     2 |       94 |     29 |        0.309 |
| S4_value  |     3 |       82 |     18 |        0.22  |
| S4_value  |     4 |       95 |     23 |        0.242 |
| S4_value  |     5 |       99 |     13 |        0.131 |
| S4_value  |     6 |       92 |      7 |        0.076 |
| S4_value  |     7 |       88 |     18 |        0.205 |