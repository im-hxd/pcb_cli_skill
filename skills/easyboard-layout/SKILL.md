---
name: easyboard-layout
description: 在嘉立创 EDA 专业版中单独做 PCB 布局、摆放器件、调整板框或重排已有 PCB，保留原理图并电气评审。
---

# PCB 布局

从同版 spec.json 和现有原理图取得板名、器件与网络。按 [布局规则](../easyboard/references/layout-rules.md) 确定机械边界、插拔空间、关键回路和分区，先离线比较候选。原有板框或器件需要重排时，向用户说明将清除旧板框、布线、过孔、覆铜以及其中的手工内容，取得授权后才追加 `--relayout`。

实际布局遵守[工程约束](../easyboard/references/engineering-rules.md)的“PCB 布局”“CLI 与验收”。先锁定结构和参考面，再排关键回路，最后优化紧凑度、装配面和丝印。仅维护规则时不执行布局流程。

默认精简。常规摆位核对极性、净空和回路。电源、接口或热源位置改变时专项查受影响路径。高压、大电流、高速、精密模拟等风险路径按[分级评审](../easyboard/references/engineering-rules.md#分级评审)深入核查。只读相关章节，按实际影响扩大范围。

下文整阶段重建步骤仅适用于新建或请求范围允许重建的任务。局部修改先确认命令的实际写入范围，不能限定时改用可控的局部操作，缺少该能力时说明限制。保留锁定器件、结构基准和无关器件的位置。复核受影响的装配空间、关键回路、相邻走线和参考面。

## 本阶段执行

1. 按[共用规则](../easyboard/SKILL.md#规则)和[流程](../easyboard/references/board-workflow.md#流程)第 1 步定位工程，只执行本阶段。已有工程使用 `project.name` 和 `project.board` 定位原板，重试始终复用原工程。缺输入时先说明缺哪一份资料。
2. 每轮写入前运行 `easyboard review --spec spec.json --read-symbols`，按[独立评审](../easyboard/references/design-review.md)自动派遣只读电气子 Agent 预审。精简模式同样派遣。收到意见并处理确认缺陷后再写入。
3. 允许整阶段重建时运行 `easyboard build spec.json --stage layout --decide agent`。上游需要改变时列出证据，只改用户指定的阶段。
4. 写入后核对实际产物。先读摘要，需要明细再用 `easyboard review <本次运行目录> --spec spec.json`。自动派遣电气、PCB、验证 子 Agent 分别复审同版原始证据，收齐意见再交付。局部修订只复核受影响项。简报结果、路径、异常和验证缺口，不逐件列通过项。

核对同步后的位号和料号、实读位置、板框、极性、相邻接插件实体和操作空间、晶振与负载电容、去耦与电源回路。涉及相应回路时按 [专项复核](../easyboard/references/physical-review.md) 记录可检查项。交付尺寸、布局预览、约束和待布线清单。保持原理图原样，到布局结束。 单阶段不自动发版。

<!-- Modified for im-hxd/pcb_cli_skill. See NOTICE.md for upstream credits and changes. -->
