---
name: easyboard-schematic
description: 在嘉立创 EDA 专业版中单独设计、绘制或修改原理图，选型并电气评审。用户只要求原理图或只改电路时使用。
---

# 设计原理图

从需求列出供电、负载、接口与工作状态。按 [规格格式](../easyboard/references/spec-format.md) 选型、核脚、写网络和明确允许悬空的引脚，按信号路径分区。新工程使用明确的工程名，已有工程定位原板，沿用图页和位号。

新选或换芯片时按[选型规则](../easyboard/references/engineering-rules.md#选型)用立创库核对料号和封装，优先成熟通用的国产方案。自购优先淘宝，立创库存不作为绘图条件。满足电气和装配条件的贴片阻容先选 0603，嘉立创贴装时同封装优先基础库。模板列出的非 0603 候选需复核原因并确认后采用，已指定的封装和料号优先。

**原理图默认 A4 横向、单页分区。** 新设计和整页重绘没有固定模板时，在生成规格时显式写入 `"schematic": {"layout": "zones", "sheetSize": "A4"}`。按信号流填写 `blocks`，从左到右、从上到下排列，按[原理图排版六项规范](../easyboard/references/layout-rules.md#原理图排版六项规范)统一蓝灰标题带、中文标题层级、器件网格与留白、水平标签、局部公共地线及备注。先调整分组和换行，仍拥挤则按功能拆为多张 A4。不要自动换成 A3、A2 或缩字硬塞。用户明确指定的纸型和已有固定模板优先，局部修改保持原图页。

实际出图按[工程约束](../easyboard/references/engineering-rules.md)的“选型”“原理图”“CLI 与验收”执行。规格缺少纸型或沿用了工具默认 `auto` 时，出图前明确设为 `A4`。核查跨页同名网络、未接脚和实际保存后的纸型。仅维护规则时不执行绘图流程。

默认精简。常规排版核对可读性和连接不变。电源、接口、换料或余量不明时专项核算。高压、大电流、高速、精密模拟等风险路径按[分级评审](../easyboard/references/engineering-rules.md#分级评审)深入核查。只读相关章节，按实际影响扩大范围。

下文整阶段重建步骤仅适用于新建或请求范围允许重建的任务。局部修改先确认命令的实际写入范围，不能限定时改用可控的局部操作，缺少该能力时说明限制。保留未涉及的图框、分区、位号和唯一 ID。核对改动引脚、同名网络、跨页端口及与 PCB 的映射。

## 本阶段执行

1. 按[共用规则](../easyboard/SKILL.md#规则)和[流程](../easyboard/references/board-workflow.md#流程)第 1 步定位工程，只执行本阶段。已有工程使用 `project.name` 和 `project.board` 定位原板，重试始终复用原工程。缺输入时先说明缺哪一份资料。
2. 每轮写入前运行 `easyboard review --spec spec.json --read-symbols`，按[独立评审](../easyboard/references/design-review.md)自动派遣只读电气子 Agent 预审。精简模式同样派遣。收到意见并处理确认缺陷后再写入。
3. 允许整阶段重建时运行 `easyboard build spec.json --stage schematic --decide agent`。上游需要改变时列出证据，只改用户指定的阶段。
4. 写入后核对实际产物。先读摘要，需要明细再用 `easyboard review <本次运行目录> --spec spec.json`。自动派遣电气、验证 子 Agent 分别复审同版原始证据，收齐意见再交付。局部修订只复核受影响项。简报结果、路径、异常和验证缺口，不逐件列通过项。

新工程由编辑器配套建立空 PCB 文档。新建后用本次报告中实际板名填写 `project.board`，供后续原位调用。已有工程只更新原理图。对新建、重排及受影响的图页检查连线、网络名、方向、跨页接口和警告。交付图页、规格、工程与板名、网表和电气结论。保持 PCB、叠层和下单文件原样，明确标出哪些变化尚待同步。 单阶段不自动发版。

<!-- Modified for im-hxd/pcb_cli_skill. See NOTICE.md for upstream credits and changes. -->
