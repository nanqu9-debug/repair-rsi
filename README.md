# Repair RSI | 可继承的布尔程序修复动作

Python 3.12.16 实测，仅用标准库。无需模型、网络或 GPU。在仓库根目录运行以下命令即可复现实验、按错误位置数分解结果并执行测试。运行会重新生成 results 下的同名文件。

    python run.py

正常结束时，分组统计的 Total 行应显示 5756、6620 和 +864，随后四项测试通过。论文中的递归组合对应 loop，固定父本对应 fixed。若只想运行某部分，可使用下列命令。

    python repair.py
    python matched.py
    python analyse.py
    python -m unittest -v
    git diff -- results

## 如何检查递归

repair.py 内的 evaluate 依次把 7 个布尔输入左折叠。整数的低位对应靠左的运算符，0 为 AND，1 为 OR。每个样本给出初始程序与目标真值表。完整真值表预先计算，solves 只返回相等与否。训练按失败题提案，验证集选择替换位置，测试集只用于事后统计。策略是一组能直接执行的 XOR 编辑，同一编辑也可成为下一轮构造新编辑的父本。外层更新器保持固定。

- results/trace.json 的 0/loop 记录种子 0 的 10 次决策。before 是动作库，parents 的异或得到 candidate，hits 为各候选可修复的失败题数，witness_start 为其中一道题的初始程序。scores 按从左到右依次换掉一个槽，slot 从 0 开始，只有超过 old 才接纳。并列取最左槽。拒绝时 slot 仅为拟替换位置。
- results/scores.csv 是每个版本的通过题数。train 除以 144，val 除以 96，test 和 shift 除以 144。frozen 和 direct 是单次基线，其余读取第 10 轮。fixed 仅限制提案父本，仍保留已接受的动作。random 随机提案，memory 暂时屏蔽当前版本已拒绝的候选。direct 全枚举后取训练覆盖率最高的六个动作。
- matched.py 用种子 100 至 199 重新生成任务。每轮各抽 9 个提案，强制求值全部动作，统计结果见 results/matched.csv，每列通过数的分母为 144（seed 除外）。
- analyse.py 汇总原始日志，test_repair.py 检查语义、拆分、决策和谱系。不同 Python 版本的随机抽样细节可能有差异。

## 可自行检验的问题

将 WEIGHTS 全部改为相等仍会偏向 HOT。若要消除全部先验，应将 sample 中的 weights 改为全 1。先预测各策略在这种条件下的期望通过率，再在副本中运行实验。更改数据分布后不要把原种子 0 的轨迹断言当成通用不变量。

这是有限动作空间内的 Harness 实验。结果不代表神经网络训练、开放域程序修复或能够自主重写外层优化器。代码和报告由 AI 辅助生成，提交者应自行复跑、审阅和补充个人分析。

