---
name: easyboard-route
description: 在嘉立创 EDA 专业版中按已有布局单独走线、重布、铺铜和检查实际铜线，保留原理图、板框和器件位置并电气评审。
---

# PCB 布线

读取同版 spec.json、原理图和已布局 PCB。核对板名、叠层、焊盘网络、原有走线和需保留的对象。重布会替换信号线、相关过孔和铺铜，先确认修改范围。按 [布线指南](../easyboard/references/routing-guide.md) 从接口、芯片和手册识别差分对、时钟、晶振与大电流路径，先安排关键通道。

实际布线遵守[工程约束](../easyboard/references/engineering-rules.md)的“PCB 布线”“CLI 与验收”。先核实际叠层、网络类和回流通道，布后查全链、狭颈、换层和最终覆铜。仅维护规则时不执行布线流程。

默认精简。普通网络核连通、间距和回流。供电、叠层或参考面改变时专项复核。高压、大电流、高速、精密模拟等风险路径按[分级评审](../easyboard/references/engineering-rules.md#分级评审)深入核查。只读相关章节，按实际影响扩大范围。

下文整阶段重建步骤仅适用于新建或请求范围允许重建的任务。局部修改先确认命令的实际写入范围，不能限定时改用可控的局部操作，缺少该能力时说明限制。保留无关走线和规则。核对受影响网络的完整路径、回流与相邻耦合。覆铜更新若影响其他区域，按实际变化扩大复核范围。

## 本阶段执行

1. 按[共用规则](../easyboard/SKILL.md#规则)和[流程](../easyboard/references/board-workflow.md#流程)第 1 步定位工程，只执行本阶段。已有工程使用 `project.name` 和 `project.board` 定位原板，重试始终复用原工程。缺输入时先说明缺哪一份资料。
2. 每轮写入前运行 `easyboard review --spec spec.json --read-symbols`，按[独立评审](../easyboard/references/design-review.md)自动派遣只读电气子 Agent 预审。精简模式同样派遣。收到意见并处理确认缺陷后再写入。
3. 允许整阶段重建时运行 `easyboard build spec.json --stage route --decide agent`。上游需要改变时列出证据，只改用户指定的阶段。
4. 写入后核对实际产物。先读摘要，需要明细再用 `easyboard review <本次运行目录> --spec spec.json`。自动派遣电气、PCB、验证 子 Agent 分别复审同版原始证据，收齐意见再交付。局部修订只复核受影响项。简报结果、路径、异常和验证缺口，不逐件列通过项。

涉及相应回路时按 [专项复核](../easyboard/references/physical-review.md) 从最终铜线复量 USB 两种插向整链、差分参考面和换层回流、晶振与载流回路，检查短台阶和直角。报告 DRC、未连接和检查范围，关键或异常网络补充实际线宽线距及相关仿真缺口。位置或连线需要改变时列出上游问题。保持布局和原理图原样，到布线结束。 单阶段不自动发版。

<!-- Modified for im-hxd/pcb_cli_skill. See NOTICE.md for upstream credits and changes. -->
