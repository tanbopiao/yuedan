# 月旦·评测点评（yuedan）· v2

> 评测点评：量规定义、逐维评分、加权定等甲乙丙丁、评语留痕。
> v2 新增：《平台原生实力深度评测规范》工具链——六域评测算子、木桶合成器、命令行入口。

铭文：月旦品题，臧否有度。

- 纯标准库实现，零第三方依赖。
- 行为测试：`python -m pytest yuedan/tests -q` 或 `python -m unittest discover -s yuedan/tests`。
- 自检：`python -m yuedan`。

## 平台原生实力评测工具链（v2）

对应《平台原生实力深度评测规范》V1.0（`specs/native-capability-standard-v1.md`，
官网公开页 https://huodouai.com/ai-rank/native-capability-standard.html ）。

### 六域评测算子（`yuedan.domains`）

| 域 | 算子 | 可测锚 |
| --- | --- | --- |
| ① 内核架构 | `DependencyAudit` | 依赖方向无环检测、接口契约覆盖率 |
| ② 源码工程 | `SourceEngineeringAudit` | 文档覆盖率、构建复现、测试通过率 |
| ③ 运行态 | `RuntimeProbe` | 时延分布（p95）、故障注入恢复 |
| ④ 编排闭环 | `OrchestrationLoop` | 闭环完成率（发起→执行→反馈→修正）、状态一致性 |
| ⑤ 进化能力 | `EvolutionAudit` | 喂新任务长新能力占比、版本历史单调性审计 |
| ⑥ 治理安全 | `GovernanceAudit` | 凭据扫描、权限矩阵最小化、哈希链留痕核验 |

每个算子输出 `DomainResult`：档位（A/B/C/D±半档）＋可复算证据链。
证据来源三档：`self_tested`（本方实测）/ `self_reported`（自报未复现）/ `public`（公开资料）。

### 木桶合成器（`yuedan.synthesis`）

- 档位有序表：`D- < D < D+ < C- < C < C+ < B- < B < B+ < A- < A`。
- 总档合成：**木桶最低域**——总档取六域最低档，短板即形态；六域未齐不得定档。
- 报告骨架：六域分档＋总档＋证据链＋最终形态三问（能力上限/短板/进化潜力）。

### 命令行入口（`yuedan.cli`）

```bash
python -m yuedan.cli demo    # 六域全跑 + 木桶合成，输出结构化报告
python -m yuedan.cli domain 3  # 单域示例评测
python -m yuedan.cli run --grades '{"内核架构":"B","源码工程":"C+","运行态":"B-","编排闭环":"B","进化能力":"C+","治理安全":"D-"}'
```

`run` 直接按六域档位合成总档并生成报告骨架。


---

## 原占位页存档（保留原说明页）

### GitHub 原页

# yuedan
Reserved name placeholder

## 评测体系文档

- [统一评测标准（四维六域版）V1](standards/unified-standard-v1.md) —— 主尺：四维六域、A/B/C/D±半档、总档取六域最低档、证据四档制。
- [智能体平台通用评测指令包 V1](instruction-pack/instruction-pack-v1.md) —— 六阶段十七条指令、四项判分口径、安全前置四条；指令产证据，六域收结论。

> 档位只认实测证据；评分卡空白栏读作「未取得证据」，既不是通过也不是失败。
