# PCB CLI Skill · 嘉立创 EDA 硬件设计

一组面向 Codex 的中文 Skill，覆盖器件选型、原理图、PCB 布局布线和设计审查。适合按阶段修改已有设计，也可以从需求开始做一块新板。

> **感谢 [@gjjjjjjjjjy](https://github.com/gjjjjjjjjjy) 开源 [EasyBoard](https://github.com/gjjjjjjjjjy/easyboard)。** 从选料、编写规格到调用编辑器并回读设计，原作者搭建的工作流是这套 Skill 的基础。也感谢 [EasyEDA 团队](https://github.com/easyeda) 提供 CLI 和原理图审查工具。欢迎访问上游项目，给原作者点一颗 ⭐。

本仓库由 [@im-hxd](https://github.com/im-hxd) 整理和定制，主要调整了工程约束、图纸排版和评审方式。项目由社区维护，与嘉立创官方无隶属关系。

## 设计习惯

- **选料**　优先采用成熟、通用的国产方案。用立创库核对料号、符号和封装，自购默认优先淘宝，用户指定渠道优先。常规绘图不查实时价格和库存。选用嘉立创贴装时再考虑基础库和贴装库存。贴片阻容优先英制 0603（公制 1608），结合耐压、实际功耗、温度降额、直流偏压和装配条件判断。
- **原理图**　优先 A4 横向、单页中文分区。先放电源入口、保护和转换，再按输入 → 调理 → 主控 → 输出排列。拥挤时按功能拆成多张 A4。按[六项排版规范](skills/easyboard/references/layout-rules.md#原理图排版六项规范)统一蓝灰分区标题栏、标题层级、网格留白、水平标签、局部公共地线和备注。具体样式取决于绘图后端支持。
- **PCB**　先固定机械边界和接口，再处理去耦、关键电流回路与参考平面。布线后按实际铜层核对回流、连通和 DRC。
- **独立评审**　整板、原理图、布局和布线每轮设计都自动派遣电气子 Agent 预审。写入并回读后，由电气和验证角色独立复审，涉及 PCB 时加派 PCB 角色。精简模式也保留该流程。宿主无法派遣时会注明待独立评审。[查看分工](skills/easyboard/references/design-review.md)
- **分级评审**　常规任务只报告结果和异常。电源、换料和工业接口专项核算。高压、大电流、高速和精密模拟等关键路径深入检查。只复用仍然有效的依据。

[工程约束与评审判据](skills/easyboard/references/engineering-rules.md) · [设计规格](skills/easyboard/references/spec-format.md) · [布局规则](skills/easyboard/references/layout-rules.md) · [布线指南](skills/easyboard/references/routing-guide.md)

## 选择入口

| Skill | 示例请求 |
| --- | --- |
| [easyboard](skills/easyboard/SKILL.md) | 给 3.3 V 传感器板选阻容，列出立创编号和封装，先不建工程。 |
| [easyboard-schematic](skills/easyboard-schematic/SKILL.md) | 只画 A4 原理图，按信号流分区，保留已有位号。 |
| [easyboard-layout](skills/easyboard-layout/SKILL.md) | 锁定接口和安装孔，只优化电源区的布局。 |
| [easyboard-route](skills/easyboard-route/SKILL.md) | 核查差分线换层回流，保留无关走线。 |
| [easyeda-cli](skills/easyeda-cli/SKILL.md) | 用本机嘉立创 EDA CLI 确认版本并列出目标工程中的板。 |
| [easyeda-schematic-review](skills/easyeda-schematic-review/SKILL.md) | 只读快查导出的 .enet 网表，报告异常和覆盖范围。 |

## 安装到 Codex

本仓库包含六个 Skill 及其配套脚本。使用前四个入口实际出图需要另装 [EasyBoard 命令行程序](https://github.com/gjjjjjjjjjy/easyboard#快速上手) 和带 CLI 的嘉立创 EDA 专业版，确保当前环境能找到 `easyboard`。离线审查导出的 `.enet` 需要 Node.js 18 或更高版本。仅读取工程规则可直接浏览 Markdown。

1. 安装好所需工具后，在 PowerShell 中运行下列命令。脚本只复制 Skill，发现同名目录会在复制前停止。已有用户可先备份旧目录，再手动选择要替换的版本。

```powershell
git clone https://github.com/im-hxd/pcb_cli_skill.git
if ($LASTEXITCODE -ne 0) { throw "克隆失败，请检查网络或已有目录" }
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $homeDir 'skills'
$entries = Get-ChildItem -LiteralPath '.\pcb_cli_skill\skills' -Directory
foreach ($entry in $entries) {
    if (Test-Path -LiteralPath (Join-Path $dest $entry.Name)) {
        throw "已存在 $($entry.Name)，请先备份并处理版本冲突"
    }
}
New-Item -Path $dest -ItemType Directory -Force | Out-Null
foreach ($entry in $entries) {
    Copy-Item -LiteralPath $entry.FullName -Destination $dest -Recurse -ErrorAction Stop
}
```

2. 重新启动 Codex，在新会话中使用上表的入口。macOS 或 Linux 可将 `skills/` 下六个同级目录放入 `$CODEX_HOME/skills`，默认路径为 `~/.codex/skills`。保留目录之间的相对位置。
3. 更新上游工具后，检查同名 Skill 是否被覆盖。修改已有工程前先备份，整板重排或重布可能清除手工铜线。

**版本说明**　本仓库未打包本地定制的 EasyBoard Python 后端。支持 `schematic.sheetSize` 的版本可以显式指定 A4。上游 [`6221e12` 的排版实现](https://github.com/gjjjjjjjjjy/easyboard/blob/6221e1259ba8598bc1a2f08e512027e21e41c1b8/easyboard/design/sch_layout.py) 使用 A4 图框区域。遇到字段不兼容时，以安装版本支持的规格为准，核实最终图框、分区和导出结果。

## 评审范围与许可

规则快查只覆盖工具实际检查的项目。投板前仍需复核关键电路、封装引脚、板厂工艺和实物验证项。这个发布包未进行出图或板级验证。

采用 [Apache License 2.0](LICENSE)。上游来源、保留的许可证与改动范围见 [NOTICE.md](NOTICE.md)。
