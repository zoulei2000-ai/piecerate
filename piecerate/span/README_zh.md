# 论文二实验代码：Agent 组织的管理幅度

论文：《宽而不平：AI Agent 组织的管理幅度、核验成本与扁平化边界》（Wide but Not Flat）。
复用论文一 Environment B 的虚构财报生成器（`piecerate/build_extract.py`），把多份财报组成一项工作，交给不同结构的 Agent 组织完成。

## 实验设计与理论的对应

| 理论量 | 实验中的实现 |
|---|---|
| 可分解性 φ | 三类工作：`parallel`（K 份财报互不依赖）、`mixed`（再加 q 道必须最后统一回答的汇总题）、`chain`（关联方链，必须读完上一份才知道下一份） |
| 管理幅度 n、深度 L | 组织树：根节点带 n 个下属；L≥2 时中间层也是主管 |
| 单下属边际负载 θ | 主管 token 对 n 的回归斜率（读汇报 r + 核验 v + 返工 h + 协调 κ 的总和） |
| 核验成本 v | 核验方式因子：`free`（主管自行决定）、`none`（要求不核验）、`spot`（要求抽查）；主管读页次数单独记录 |
| 上下文容量 C | 可选 `context_cap`：单次调用输入 token 超过上限即视为溢出 |
| 出错技术 λ、γ | 单 Agent 在 K = 1…64 下的每份正确率 |
| 控制损失 α、η | 逐层保真度：下属交上来是正确的记录，主管上交时是否仍正确 |

## 运行顺序

```bash
pip install -r requirements.txt
python -m pytest tests/test_span.py -q                      # 自检，不调用 API
python -m piecerate.span.run configs/span_smoke_scripted.json  # 脚本 Agent 跑通全流程（几秒）

export OPENROUTER_API_KEY=...
# 精简版（正式采用，共 314 个单元，每个配置设有预算上限 budget_usd，到达即停止开始新单元）
python -m piecerate.span.run configs/span_lite_pilot.json      # 1. 试点，16 个单元，先看花费
python -m piecerate.span.run configs/span_lite_calibrate.json  # 2. 参数校准，84 个单元
python -m piecerate.span.run configs/span_lite_main.json       # 3. 主实验，180 个单元
python -m piecerate.span.run configs/span_lite_verify.json     # 4. 核验对照，12 个单元
python -m piecerate.span.run configs/span_lite_depth.json      # 5. 多层结构，12 个单元
python -m piecerate.span.run configs/span_lite_frontier.json   # 6. 前沿模型外部效度，10 个单元

python -m piecerate.span.analyze results/span_lite_calibrate results/span_lite_main results/span_lite_verify --plots
python -m piecerate.span.analyze results/span_lite_depth
python -m piecerate.span.analyze results/span_lite_calibrate results/span_lite_frontier
```

原版完整设计（`span_calibrate / span_main / span_depth`，约 900 个单元）保留备用，经费允许时可作为扩展。

## 成本控制

- 每次调用都向 OpenRouter 请求用量统计，`runs.jsonl` 的 `cost_usd` 是实际花费，`cached_tokens` 是缓存命中的输入 token。
- Claude 模型自动加缓存断点（系统提示 + 最新一条消息）；DeepSeek、Qwen 由服务商自动缓存。
- `budget_usd`：本配置累计花费达到上限后不再开始新单元，可随时调高后重跑续上。

任何命令加 `--dry` 只列出待运行单元，不调用 API。运行可随时中断，重跑时自动跳过已完成单元。
并发上限：配置里的 `workers`（同时运行的单元数）和环境变量 `SPAN_MAX_CONCURRENT`（同时进行的 API 调用数，默认 16）。

## 输出

- `results/<实验>/runs.jsonl`：每个单元一行（结构、评分、各角色 token、核验读取、逐层保真度）
- `results/<实验>/traces/<run_id>.json`：完整组织树与每个 Agent 的对话
- `analyze` 生成 `report.md`、`summary.csv` 和图

## 注意

- 脚本 Agent（`scripted.py`）的行为参数是人为设定的，只用于自检和参数还原测试，它的输出不是实验结果。
- 精简版的模型 ID 已在 OpenRouter 核对存在，但 Qwen3.5-9B 的工具调用稳定性要在校准阶段确认；若小模型频繁不调用工具，在报告中如实记录，不要替换模型。
- 分析计划已在运行前写定：`configs/span_分析计划_运行前锁定.md`。
