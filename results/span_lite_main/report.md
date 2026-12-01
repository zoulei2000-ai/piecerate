# 管理幅度实验分析报告

运行数：356；数据目录：results/span_lite_main, results/span_lite_calibrate, results/span_lite_verify

## 1. 各组织结构的质量、成本与效率

| family   | agent               | verify   |   depth |   span |   runs |   quality |   success |   tokens |   units_per_mtok |   cost_usd |   mgr_reads |   overflow |
|:---------|:--------------------|:---------|--------:|-------:|-------:|----------:|----------:|---------:|-----------------:|-----------:|------------:|-----------:|
| chain    | deepseek-v4.1-flash | free     |       0 |      0 |      3 |     1     |     1     |  43759   |          162.84  |      0.005 |     nan     |          0 |
| chain    | deepseek-v4.1-flash | free     |       1 |      2 |      3 |     1     |     1     |  80316   |           89.304 |      0.01  |      18     |          0 |
| chain    | deepseek-v4.1-flash | free     |       1 |      4 |      3 |     1     |     1     | 117296   |           60.844 |      0.016 |      17.667 |          0 |
| chain    | deepseek-v4.1-flash | free     |       1 |      8 |      3 |     0.952 |     0.667 | 109180   |           62.725 |      0.013 |      18     |          0 |
| chain    | deepseek-v4.1-flash | free     |       1 |     16 |      3 |     1     |     1     |  85519.3 |           85.062 |      0.011 |      18     |          0 |
| chain    | deepseek-v4.1-flash | none     |       1 |      2 |      3 |     1     |     1     |  89824.7 |           81.996 |      0.012 |      10.667 |          0 |
| chain    | deepseek-v4.1-flash | none     |       1 |      4 |      3 |     1     |     1     |  75586.7 |           98.991 |      0.012 |      13.333 |          0 |
| chain    | deepseek-v4.1-flash | none     |       1 |      8 |      3 |     1     |     1     |  85101   |           88.159 |      0.014 |      15.667 |          0 |
| chain    | deepseek-v4.1-flash | none     |       1 |     16 |      3 |     1     |     1     |  75172   |           98.294 |      0.011 |       7.333 |          0 |
| chain    | qwen3.5-27b         | free     |       0 |      0 |      2 |     1     |     1     |  51950.5 |          135.498 |      0.045 |     nan     |          0 |
| chain    | qwen3.5-27b         | free     |       1 |      2 |      3 |     1     |     1     | 193070   |           40.036 |      0.082 |      10.333 |          0 |
| chain    | qwen3.5-27b         | free     |       1 |      4 |      3 |     1     |     1     | 143581   |           58.862 |      0.087 |      17     |          0 |
| chain    | qwen3.5-27b         | free     |       1 |      8 |      3 |     1     |     1     | 115104   |           87.608 |      0.049 |      15.333 |          0 |
| chain    | qwen3.5-27b         | free     |       1 |     16 |      3 |     1     |     1     | 111442   |           88.944 |      0.05  |      14     |          0 |
| chain    | qwen3.5-27b         | none     |       1 |      2 |      3 |     1     |     1     | 139439   |           94.189 |      0.068 |       5.333 |          0 |
| chain    | qwen3.5-27b         | none     |       1 |      4 |      3 |     1     |     1     | 120528   |           92.098 |      0.071 |      10     |          0 |
| chain    | qwen3.5-27b         | none     |       1 |      8 |      3 |     1     |     1     |  93933.7 |           85.709 |      0.058 |       9     |          0 |
| chain    | qwen3.5-27b         | none     |       1 |     16 |      3 |     0.952 |     0.667 |  94723.3 |           81.291 |      0.055 |      10.667 |          0 |
| chain    | qwen3.5-9b          | free     |       0 |      0 |      3 |     1     |     1     | 101275   |           69.622 |      0.012 |     nan     |          0 |
| chain    | qwen3.5-9b          | free     |       1 |      2 |      3 |     0.857 |     0.667 | 108425   |           86.988 |      0.009 |      18     |          0 |
| chain    | qwen3.5-9b          | free     |       1 |      4 |      3 |     0.905 |     0.667 | 129516   |           68.312 |      0.011 |      19     |          0 |
| chain    | qwen3.5-9b          | free     |       1 |      8 |      3 |     0.857 |     0.667 | 299477   |           37.837 |      0.024 |      15.333 |          0 |
| chain    | qwen3.5-9b          | free     |       1 |     16 |      3 |     0.905 |     0.333 |  74525.3 |           85.163 |      0.006 |       4     |          0 |
| chain    | qwen3.5-9b          | none     |       1 |      2 |      3 |     1     |     1     | 111218   |           75.636 |      0.009 |       6     |          0 |
| chain    | qwen3.5-9b          | none     |       1 |      4 |      3 |     1     |     1     |  83390.3 |           86.806 |      0.007 |      12     |          0 |
| chain    | qwen3.5-9b          | none     |       1 |      8 |      3 |     0.952 |     0.667 |  88311   |           76.806 |      0.008 |       4     |          0 |
| chain    | qwen3.5-9b          | none     |       1 |     16 |      3 |     0.905 |     0.667 | 218115   |           57.116 |      0.018 |       9.333 |          0 |
| mixed    | deepseek-v4.1-flash | free     |       0 |      0 |      3 |     1     |     1     | 267024   |          135.24  |      0.021 |     nan     |          0 |
| mixed    | deepseek-v4.1-flash | free     |       1 |      2 |      3 |     1     |     1     | 482898   |           74.795 |      0.027 |      96     |          0 |
| mixed    | deepseek-v4.1-flash | free     |       1 |      4 |      3 |     1     |     1     | 502377   |           73.814 |      0.037 |      84.667 |          0 |
| mixed    | deepseek-v4.1-flash | free     |       1 |      8 |      3 |     0.991 |     0.667 | 514637   |           87.304 |      0.031 |      71.667 |          0 |
| mixed    | deepseek-v4.1-flash | free     |       1 |     16 |      3 |     1     |     1     | 600742   |           61.783 |      0.039 |      88.333 |          0 |
| mixed    | deepseek-v4.1-flash | none     |       1 |      2 |      3 |     1     |     1     | 459928   |           80.323 |      0.028 |      26.667 |          0 |
| mixed    | deepseek-v4.1-flash | none     |       1 |      4 |      3 |     1     |     1     | 245484   |          152.347 |      0.026 |       8.333 |          0 |
| mixed    | deepseek-v4.1-flash | none     |       1 |      8 |      3 |     1     |     1     | 198548   |          186.454 |      0.028 |      10     |          0 |
| mixed    | deepseek-v4.1-flash | none     |       1 |     16 |      3 |     0.991 |     0.667 | 223294   |          168.125 |      0.028 |      14     |          0 |
| mixed    | qwen3.5-27b         | free     |       0 |      0 |      3 |     0.963 |     0.667 | 301687   |          133.894 |      0.14  |     nan     |          0 |
| mixed    | qwen3.5-27b         | free     |       1 |      2 |      3 |     0.972 |     0.667 | 219789   |          159.561 |      0.113 |       0     |          0 |
| mixed    | qwen3.5-27b         | free     |       1 |      4 |      3 |     0.935 |     0.333 | 195422   |          172.926 |      0.143 |       0     |          0 |
| mixed    | qwen3.5-27b         | free     |       1 |      8 |      3 |     1     |     1     | 260086   |          142.909 |      0.215 |       8     |          0 |
| mixed    | qwen3.5-27b         | free     |       1 |     16 |      3 |     0.972 |     0.667 | 222582   |          162.135 |      0.255 |       5     |          0 |
| mixed    | qwen3.5-27b         | none     |       1 |      2 |      3 |     0.88  |     0     | 165773   |          191.099 |      0.087 |       0     |          0 |
| mixed    | qwen3.5-27b         | none     |       1 |      4 |      3 |     0.944 |     0.333 | 172893   |          197.105 |      0.137 |       0     |          0 |
| mixed    | qwen3.5-27b         | none     |       1 |      8 |      3 |     0.972 |     0.667 | 201809   |          174.058 |      0.173 |       0     |          0 |
| mixed    | qwen3.5-27b         | none     |       1 |     16 |      3 |     0.926 |     0.333 | 207713   |          161.374 |      0.219 |       0     |          0 |
| mixed    | qwen3.5-397b        | free     |       0 |      0 |      3 |     0.667 |     0.667 | 272323   |           90.069 |      0.236 |     nan     |          0 |
| mixed    | qwen3.5-9b          | free     |       0 |      0 |      3 |     0.944 |     0.333 | 202844   |          168.439 |      0.024 |     nan     |          0 |
| mixed    | qwen3.5-9b          | free     |       1 |      2 |      3 |     0.796 |     0     | 138128   |          217.439 |      0.011 |       5     |          0 |
| mixed    | qwen3.5-9b          | free     |       1 |      4 |      3 |     0.787 |     0     | 120983   |          235.488 |      0.014 |       0     |          0 |
| mixed    | qwen3.5-9b          | free     |       1 |      8 |      3 |     0.722 |     0     | 116876   |          236.107 |      0.017 |       0     |          0 |
| mixed    | qwen3.5-9b          | free     |       1 |     16 |      3 |     0.769 |     0     | 146594   |          188.993 |      0.016 |       0     |          0 |
| mixed    | qwen3.5-9b          | none     |       1 |      2 |      3 |     0.769 |     0     | 179854   |          153.917 |      0.015 |       0     |          0 |
| mixed    | qwen3.5-9b          | none     |       1 |      4 |      3 |     0.843 |     0     | 164532   |          199.948 |      0.015 |       0     |          0 |
| mixed    | qwen3.5-9b          | none     |       1 |      8 |      3 |     0.824 |     0     | 127243   |          250.715 |      0.013 |       0     |          0 |
| mixed    | qwen3.5-9b          | none     |       1 |     16 |      3 |     0.769 |     0     | 119473   |          234.707 |      0.013 |       2.667 |          0 |
| parallel | deepseek-v4.1-flash | free     |       0 |      0 |     21 |     1     |     1     | 148786   |          225.955 |      0.007 |     nan     |          0 |
| parallel | deepseek-v4.1-flash | free     |       1 |      2 |      3 |     1     |     1     | 542568   |           59.015 |      0.04  |      68     |          0 |
| parallel | deepseek-v4.1-flash | free     |       1 |      4 |      3 |     1     |     1     | 558702   |           62.934 |      0.04  |      80.333 |          0 |
| parallel | deepseek-v4.1-flash | free     |       1 |      8 |      3 |     0.99  |     0.667 | 430415   |           78.502 |      0.042 |      69     |          0 |
| parallel | deepseek-v4.1-flash | free     |       1 |     16 |      3 |     0.99  |     0.667 | 519492   |           67.051 |      0.04  |      81     |          0 |
| parallel | deepseek-v4.1-flash | none     |       1 |      2 |      3 |     1     |     1     | 337447   |           96.69  |      0.024 |       8     |          0 |
| parallel | deepseek-v4.1-flash | none     |       1 |      4 |      3 |     1     |     1     | 292659   |          112.582 |      0.029 |      11.667 |          0 |
| parallel | deepseek-v4.1-flash | none     |       1 |      8 |      3 |     1     |     1     | 211123   |          173.715 |      0.027 |      11.333 |          0 |
| parallel | deepseek-v4.1-flash | none     |       1 |     16 |      3 |     1     |     1     | 198901   |          172.665 |      0.032 |       6.667 |          0 |
| parallel | deepseek-v4.1-flash | spot     |       1 |      2 |      3 |     1     |     1     | 205545   |           80.419 |      0.018 |      44.667 |          0 |
| parallel | deepseek-v4.1-flash | spot     |       1 |      4 |      3 |     1     |     1     | 239242   |           70.327 |      0.023 |      45     |          0 |
| parallel | deepseek-v4.1-flash | spot     |       1 |      8 |      3 |     0.958 |     0.667 | 210059   |           74.263 |      0.025 |      44     |          0 |
| parallel | deepseek-v4.1-flash | spot     |       1 |     16 |      3 |     1     |     1     | 230787   |           71.176 |      0.023 |      48     |          0 |
| parallel | qwen3.5-27b         | free     |       0 |      0 |     21 |     0.984 |     0.81  | 154591   |          185.518 |      0.058 |     nan     |          0 |
| parallel | qwen3.5-27b         | free     |       1 |      2 |      3 |     1     |     1     | 193261   |          178.506 |      0.108 |       4.667 |          0 |
| parallel | qwen3.5-27b         | free     |       1 |      4 |      3 |     1     |     1     | 182057   |          182.375 |      0.114 |       0     |          0 |
| parallel | qwen3.5-27b         | free     |       1 |      8 |      3 |     1     |     1     | 190687   |          168.231 |      0.157 |       4     |          0 |
| parallel | qwen3.5-27b         | free     |       1 |     16 |      3 |     1     |     1     | 185336   |          178.271 |      0.187 |       1     |          0 |
| parallel | qwen3.5-27b         | none     |       1 |      2 |      3 |     1     |     1     | 215136   |          150.945 |      0.105 |       0     |          0 |
| parallel | qwen3.5-27b         | none     |       1 |      4 |      3 |     1     |     1     | 207437   |          155.254 |      0.131 |       0     |          0 |
| parallel | qwen3.5-27b         | none     |       1 |      8 |      3 |     1     |     1     | 161882   |          197.683 |      0.153 |       0     |          0 |
| parallel | qwen3.5-27b         | none     |       1 |     16 |      3 |     1     |     1     | 216771   |          149.279 |      0.195 |       0     |          0 |
| parallel | qwen3.5-397b        | free     |       0 |      0 |     21 |     0.996 |     0.952 | 256688   |          162.007 |      0.142 |     nan     |          0 |
| parallel | qwen3.5-397b        | free     |       1 |      2 |      3 |     1     |     1     | 206599   |          161.852 |      0.256 |       8     |          0 |
| parallel | qwen3.5-397b        | free     |       1 |      4 |      3 |     1     |     1     | 289217   |          112.826 |      0.366 |      26     |          0 |
| parallel | qwen3.5-397b        | free     |       1 |      8 |      3 |     1     |     1     | 250643   |          134.58  |      0.419 |      14     |          0 |
| parallel | qwen3.5-397b        | free     |       1 |     16 |      3 |     1     |     1     | 276021   |          121.397 |      0.468 |      16     |          0 |
| parallel | qwen3.5-397b        | none     |       1 |      2 |      3 |     1     |     1     | 203709   |          162.98  |      0.211 |       0     |          0 |
| parallel | qwen3.5-397b        | none     |       1 |      4 |      3 |     1     |     1     | 157495   |          204.465 |      0.303 |       0     |          0 |
| parallel | qwen3.5-397b        | none     |       1 |      8 |      3 |     1     |     1     | 197054   |          162.742 |      0.397 |       0     |          0 |
| parallel | qwen3.5-397b        | none     |       1 |     16 |      3 |     1     |     1     | 274302   |          119.796 |      0.506 |       4.333 |          0 |
| parallel | qwen3.5-9b          | free     |       0 |      0 |     21 |     0.872 |     0.571 | 115170   |          232.614 |      0.011 |     nan     |          0 |
| parallel | qwen3.5-9b          | free     |       1 |      2 |      3 |     0.865 |     0     | 160033   |          175.209 |      0.015 |       0     |          0 |
| parallel | qwen3.5-9b          | free     |       1 |      4 |      3 |     0.844 |     0     | 130820   |          206.604 |      0.013 |       0     |          0 |
| parallel | qwen3.5-9b          | free     |       1 |      8 |      3 |     0.854 |     0     |  90487   |          302.105 |      0.013 |       0     |          0 |
| parallel | qwen3.5-9b          | free     |       1 |     16 |      3 |     0.844 |     0     | 128071   |          216.919 |      0.02  |       0     |          0 |
| parallel | qwen3.5-9b          | none     |       1 |      2 |      3 |     0.844 |     0     | 139871   |          194.319 |      0.014 |       0     |          0 |
| parallel | qwen3.5-9b          | none     |       1 |      4 |      3 |     0.792 |     0     | 122398   |          207.87  |      0.013 |       0     |          0 |
| parallel | qwen3.5-9b          | none     |       1 |      8 |      3 |     0.823 |     0     |  88626.7 |          301.255 |      0.011 |       0     |          0 |
| parallel | qwen3.5-9b          | none     |       1 |     16 |      3 |     0.833 |     0     | 119750   |          226.521 |      0.021 |       0     |          0 |

## 2. 出错技术参数 λ、γ（单 Agent，parallel 任务）

| agent               |   lambda |    gamma |   n_K | note                              | lambda_ci                                   | gamma_ci                                                         |   gamma_gt_1_p |
|:--------------------|---------:|---------:|------:|:----------------------------------|:--------------------------------------------|:-----------------------------------------------------------------|---------------:|
| deepseek-v4.1-flash | nan      | nan      |     0 | 有效 K 少于 3 个（正确率为 0 或 1 的 K 无法取对数） | nan                                         | nan                                                              |       nan      |
| qwen3.5-27b         | nan      | nan      |     2 | 有效 K 少于 3 个（正确率为 0 或 1 的 K 无法取对数） | nan                                         | nan                                                              |       nan      |
| qwen3.5-397b        | nan      | nan      |     1 | 有效 K 少于 3 个（正确率为 0 或 1 的 K 无法取对数） | nan                                         | nan                                                              |       nan      |
| qwen3.5-9b          |   0.0083 |   2.0081 |     5 | nan                               | [0.0004845314171613879, 0.1409862784841764] | [np.float64(1.2964359369092229), np.float64(2.7197802195134173)] |         0.0027 |

## 3. 单下属边际负载 θ（份财报当量）

| family   | agent               | verify   |   mgr_tokens_per_sub |        se |   solo_tokens_per_report |   theta_reports |   verify_reads_per_sub |
|:---------|:--------------------|:---------|---------------------:|----------:|-------------------------:|----------------:|-----------------------:|
| chain    | deepseek-v4.1-flash | free     |             241.483  |  792.839  |                  5530.39 |          0.0437 |                 4.1979 |
| chain    | deepseek-v4.1-flash | none     |             -75.6536 |  416.346  |                  5530.39 |         -0.0137 |                 2.7708 |
| chain    | qwen3.5-27b         | free     |           -1576.08   | 3342.2    |                  6511.54 |         -0.242  |                 3.0521 |
| chain    | qwen3.5-27b         | none     |              -2.5565 | 2355.34   |                  6511.54 |         -0.0004 |                 1.7396 |
| chain    | qwen3.5-9b          | free     |           -5502.67   | 2872.61   |                  5981.2  |         -0.92   |                 3.9792 |
| chain    | qwen3.5-9b          | none     |            1783.69   |  815.764  |                  5981.2  |          0.2982 |                 1.7708 |
| mixed    | deepseek-v4.1-flash | free     |           14643.2    | 4835.35   |                  5530.39 |          2.6478 |                20.9115 |
| mixed    | deepseek-v4.1-flash | none     |            1875.16   | 3137.62   |                  5530.39 |          0.3391 |                 4.3854 |
| mixed    | qwen3.5-27b         | free     |            2647.09   | 2149.49   |                  6511.54 |          0.4065 |                 0.3281 |
| mixed    | qwen3.5-27b         | none     |             942.641  |  872.432  |                  6511.54 |          0.1448 |                 0      |
| mixed    | qwen3.5-9b          | free     |             362.981  | 1054.51   |                  5981.2  |          0.0607 |                 0.625  |
| mixed    | qwen3.5-9b          | none     |             117.845  |  974.494  |                  5981.2  |          0.0197 |                 0.0417 |
| parallel | deepseek-v4.1-flash | free     |            2012.58   | 5883.03   |                  5530.39 |          0.3639 |                16.9427 |
| parallel | deepseek-v4.1-flash | none     |            2439.4    | 1990.23   |                  5530.39 |          0.4411 |                 2.1875 |
| parallel | deepseek-v4.1-flash | spot     |            2842.58   | 2109.83   |                  5530.39 |          0.514  |                10.5208 |
| parallel | qwen3.5-27b         | free     |            -251.155  | 1044.91   |                  6511.54 |         -0.0386 |                 0.724  |
| parallel | qwen3.5-27b         | none     |             356.373  |  116.491  |                  6511.54 |          0.0547 |                 0      |
| parallel | qwen3.5-397b        | free     |            2656.07   | 2261.46   |                  8240.97 |          0.3223 |                 3.3125 |
| parallel | qwen3.5-397b        | none     |            2219.46   | 1691.89   |                  8240.97 |          0.2693 |                 0.0677 |
| parallel | qwen3.5-9b          | free     |             478.794  |   87.9325 |                  5981.2  |          0.08   |                 0      |
| parallel | qwen3.5-9b          | none     |             398.59   |  127.863  |                  5981.2  |          0.0666 |                 0      |

## 4. 不可拆分部分 b（份财报当量）

| agent               |   K |   q |   b_reports |
|:--------------------|----:|----:|------------:|
| deepseek-v4.1-flash |  32 |   4 |      16.085 |
| qwen3.5-27b         |  32 |   4 |      -6.263 |
| qwen3.5-397b        |  32 |   4 |      -9.191 |
| qwen3.5-9b          |  32 |   4 |      -8.899 |

## 5. 控制损失 α、η 与保真度最优幅度

| agent               | note                        |    alpha |      eta |   n_phi_star |
|:--------------------|:----------------------------|---------:|---------:|-------------:|
| deepseek-v4.1-flash | 保真度为 1 的幅度过多，无法拟合（说明转述几乎无损） | nan      | nan      |     nan      |
| qwen3.5-27b         | 保真度为 1 的幅度过多，无法拟合（说明转述几乎无损） | nan      | nan      |     nan      |
| qwen3.5-397b        | 保真度为 1 的幅度过多，无法拟合（说明转述几乎无损） | nan      | nan      |     nan      |
| qwen3.5-9b          | nan                         |   0.0095 |   0.0005 |      12.1231 |

## 6. 倒 U 检验（单层组织，效率 = 合格单位/百万 token）

| family   | agent               | verify   | y              |       b1 |       b2 |     p_b2 |   n_obs |   slope_t_low |   slope_t_high |   lind_mehlum_p |     peak |   peak_se |   peak_in_range | note                   |
|:---------|:--------------------|:---------|:---------------|---------:|---------:|---------:|--------:|--------------:|---------------:|----------------:|---------:|----------:|----------------:|:-----------------------|
| chain    | deepseek-v4.1-flash | free     | units_per_mtok |  -9.8881 |   0.5575 |   0.2242 |      12 |       -1.1959 |         1.2051 |          0.8859 | nan      |  nan      |             nan | nan                    |
| chain    | deepseek-v4.1-flash | free     | quality        |  -0.0174 |   0.0009 |   0.425  |      12 |       -0.7977 |         0.7977 |          0.7875 | nan      |  nan      |             nan | nan                    |
| chain    | deepseek-v4.1-flash | none     | units_per_mtok |   1.148  |  -0.0234 |   0.9623 |      12 |        0.1189 |         0.0719 |          0.5287 |  24.509  |  294.405  |               0 | nan                    |
| chain    | deepseek-v4.1-flash | none     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| chain    | qwen3.5-27b         | free     | units_per_mtok |  13.4442 |  -0.5505 |   0.4708 |      12 |        0.8378 |        -0.4553 |          0.3245 |  12.2119 |    4.0413 |               1 | nan                    |
| chain    | qwen3.5-27b         | free     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| chain    | qwen3.5-27b         | none     | units_per_mtok |  -2.0048 |   0.0582 |   0.9501 |      12 |       -0.0962 |        -0.0181 |          0.5383 | nan      |  nan      |             nan | nan                    |
| chain    | qwen3.5-27b         | none     | quality        |   0.0042 |  -0.0004 |   0.425  |      12 |        0.7977 |        -0.7977 |          0.2125 |   5.0308 |    0      |               1 | nan                    |
| chain    | qwen3.5-9b          | free     | units_per_mtok | -18.1569 |   0.9922 |   0.2651 |      12 |       -0.9003 |         1.4824 |          0.9309 | nan      |  nan      |             nan | nan                    |
| chain    | qwen3.5-9b          | free     | quality        |  -0.0033 |   0.0003 |   0.8148 |      12 |       -0.268  |         0.2243 |          0.6057 | nan      |  nan      |             nan | nan                    |
| chain    | qwen3.5-9b          | none     | units_per_mtok |   2.2716 |  -0.2146 |   0.1647 |      12 |        0.2341 |        -1.7415 |          0.4075 |   5.2918 |   11.9121 |               1 | nan                    |
| chain    | qwen3.5-9b          | none     | quality        |  -0.009  |   0.0001 |   0.9599 |      12 |       -0.4107 |        -0.1783 |          0.6593 | nan      |  nan      |             nan | nan                    |
| mixed    | deepseek-v4.1-flash | free     | units_per_mtok |   5.6945 |  -0.3548 |   0.6241 |      12 |        0.3677 |        -0.6544 |          0.3566 |   8.0243 |    4.0904 |               1 | nan                    |
| mixed    | deepseek-v4.1-flash | free     | quality        |  -0.0034 |   0.0002 |   0.425  |      12 |       -0.7977 |         0.7977 |          0.7875 | nan      |  nan      |             nan | nan                    |
| mixed    | deepseek-v4.1-flash | none     | units_per_mtok |  32.4479 |  -1.4949 |   0      |      12 |        7.6878 |        -6.1698 |          0      |  10.8526 |    0.8842 |               1 | nan                    |
| mixed    | deepseek-v4.1-flash | none     | quality        |   0.0008 |  -0.0001 |   0.425  |      12 |        0.7977 |        -0.7977 |          0.2125 |   5.0308 |    0      |               1 | nan                    |
| mixed    | qwen3.5-27b         | free     | units_per_mtok |  -6.051  |   0.3111 |   0.4777 |      12 |       -0.8773 |         0.5566 |          0.8099 | nan      |  nan      |             nan | nan                    |
| mixed    | qwen3.5-27b         | free     | quality        |   0.0094 |  -0.0004 |   0.3638 |      12 |        0.9541 |        -0.7244 |          0.2344 |  10.6732 |    2.9895 |               1 | nan                    |
| mixed    | qwen3.5-27b         | none     | units_per_mtok |  -3.4961 |   0.0563 |   0.8063 |      12 |       -1.1911 |        -0.4584 |          0.8832 | nan      |  nan      |             nan | nan                    |
| mixed    | qwen3.5-27b         | none     | quality        |   0.031  |  -0.0016 |   0.1469 |      12 |        1.7875 |        -1.1692 |          0.1212 |   9.849  |    1.0225 |               1 | nan                    |
| mixed    | qwen3.5-9b          | free     | units_per_mtok |   9.6695 |  -0.6609 |   0.6576 |      12 |        0.3103 |        -0.5971 |          0.3782 |   7.3159 |    5.2196 |               1 | nan                    |
| mixed    | qwen3.5-9b          | free     | quality        |  -0.0248 |   0.0012 |   0.5817 |      12 |       -0.5695 |         0.5132 |          0.7155 | nan      |  nan      |             nan | nan                    |
| mixed    | qwen3.5-9b          | none     | units_per_mtok |  29.1519 |  -1.3044 |   0.264  |      12 |        1.3355 |        -0.8519 |          0.1971 |  11.1741 |    1.3475 |               1 | nan                    |
| mixed    | qwen3.5-9b          | none     | quality        |   0.0217 |  -0.0013 |   0.5555 |      12 |        0.5448 |        -0.6325 |          0.2929 |   8.4757 |    1.0888 |               1 | nan                    |
| parallel | deepseek-v4.1-flash | free     | units_per_mtok |   6.4885 |  -0.3201 |   0.4627 |      12 |        0.9866 |        -0.5383 |          0.2952 |  10.1347 |    3.0014 |               1 | nan                    |
| parallel | deepseek-v4.1-flash | free     | quality        |  -0.0029 |   0.0001 |   0.7318 |      12 |       -0.5896 |         0.136  |          0.7223 | nan      |  nan      |             nan | nan                    |
| parallel | deepseek-v4.1-flash | none     | units_per_mtok |  21.7682 |  -0.8801 |   0.2694 |      12 |        1.4146 |        -0.6505 |          0.2577 |  12.3666 |    2.4817 |               1 | nan                    |
| parallel | deepseek-v4.1-flash | none     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| parallel | deepseek-v4.1-flash | spot     | units_per_mtok |  -1.6319 |   0.0664 |   0.6025 |      12 |       -0.6423 |         0.3134 |          0.7397 | nan      |  nan      |             nan | nan                    |
| parallel | deepseek-v4.1-flash | spot     | quality        |  -0.0152 |   0.0008 |   0.425  |      12 |       -0.7977 |         0.7977 |          0.7875 | nan      |  nan      |             nan | nan                    |
| parallel | qwen3.5-27b         | free     | units_per_mtok |  -3.6583 |   0.1878 |   0.3503 |      12 |       -0.4419 |         0.6018 |          0.7264 | nan      |  nan      |             nan | nan                    |
| parallel | qwen3.5-27b         | free     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| parallel | qwen3.5-27b         | none     | units_per_mtok |  17.3044 |  -0.937  |   0.0096 |      12 |        2.8219 |        -2.3379 |          0.0097 |   9.2336 |    0.4514 |               1 | nan                    |
| parallel | qwen3.5-27b         | none     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| parallel | qwen3.5-397b        | free     | units_per_mtok |  -7.3559 |   0.3099 |   0.6358 |      12 |       -0.5142 |         0.398  |          0.6964 | nan      |  nan      |             nan | nan                    |
| parallel | qwen3.5-397b        | free     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| parallel | qwen3.5-397b        | none     | units_per_mtok |   4.5118 |  -0.4842 |   0.2332 |      12 |        0.3364 |        -2.8691 |          0.3683 |   4.6595 |    5.6892 |               1 | nan                    |
| parallel | qwen3.5-397b        | none     | quality        | nan      | nan      | nan      |     nan |      nan      |       nan      |        nan      | nan      |  nan      |             nan | quality 在各幅度下完全相同，无法检验 |
| parallel | qwen3.5-9b          | free     | units_per_mtok |  43.2991 |  -2.1931 |   0      |      12 |        4.8607 |        -3.4354 |          0.0003 |   9.8717 |    0.8075 |               1 | nan                    |
| parallel | qwen3.5-9b          | free     | quality        |  -0.0024 |   0.0001 |   0.9751 |      12 |       -0.0613 |         0.0025 |          0.5245 | nan      |  nan      |             nan | nan                    |
| parallel | qwen3.5-9b          | none     | units_per_mtok |  36.4978 |  -1.8392 |   0.0473 |      12 |        2.0637 |        -1.7919 |          0.0366 |   9.9222 |    0.8204 |               1 | nan                    |
| parallel | qwen3.5-9b          | none     | quality        |  -0.0077 |   0.0005 |   0.8856 |      12 |       -0.1173 |         0.1774 |          0.5704 | nan      |  nan      |             nan | nan                    |

## 7. 理论预测与观测

| family   | agent      | verify   |   K |   n_quality |   n_efficiency |   Q_best |   Q_solo | hierarchy_beats_solo   |   obs_n_quality |   obs_n_efficiency |
|:---------|:-----------|:---------|----:|------------:|---------------:|---------:|---------:|:-----------------------|----------------:|-------------------:|
| chain    | qwen3.5-9b | free     |   6 |           1 |              1 |  nan     |    0.739 | False                  |               0 |                  2 |
| chain    | qwen3.5-9b | none     |   6 |           6 |              6 |    0.927 |    0.739 | True                   |               2 |                  4 |
| mixed    | qwen3.5-9b | free     |  32 |           1 |              1 |  nan     |    0.011 | False                  |               0 |                  8 |
| mixed    | qwen3.5-9b | none     |  32 |           1 |              1 |  nan     |    0.011 | False                  |               4 |                  8 |
| parallel | qwen3.5-9b | free     |  32 |          43 |             43 |    0.744 |    0     | True                   |               0 |                  8 |
| parallel | qwen3.5-9b | none     |  32 |          49 |             49 |    0.77  |    0     | True                   |               2 |                  8 |

说明：观测列中 n=0 表示单 Agent 最优。
