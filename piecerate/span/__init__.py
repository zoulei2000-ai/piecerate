"""管理幅度实验（论文二：Wide but Not Flat）。

复用论文一 Environment B 的虚构财报生成器，把多份财报组成一项“工作”，
交给不同管理幅度 n、层级深度 L 的 Agent 组织完成，测量质量、token 成本与逐层信息保真度。

模块：
  tasks.py    工作生成（parallel / mixed / chain 三类任务，对应可分解性高 / 中 / 低）
  grading.py  评分与统一的汇总题计算
  org.py      组织树、工具接口、LLM Agent 循环
  scripted.py 脚本 Agent（参数已知，只用于流水线自检和参数还原测试，不产生实验结论）
  run.py      网格运行器（并行、可断点续跑、配对设计）
  analyze.py  参数估计（λ、γ、θ、α、η）、倒 U 检验、理论预测与观测对比
"""
