# 来源与致谢

本仓库是 im-hxd 整理的社区定制版。感谢以下开源项目的作者和贡献者。各项目保留原有版权与许可声明。

| 收录目录 | 上游与许可证 | 本仓库的整理内容 |
| --- | --- | --- |
| `skills/easyboard`、`easyboard-schematic`、`easyboard-layout`、`easyboard-route` | [gjjjjjjjjjy/easyboard](https://github.com/gjjjjjjjjjy/easyboard) · [Apache-2.0](LICENSE) | 整理四个入口、拆分命令流程，补充 0603、A4 功能分区、模块次序、接口保护、布局布线与分级评审约束。 |
| `skills/easyeda-cli` | [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill) · [Apache-2.0](skills/easyeda-cli/LICENSE) | 收录本地安装版本的检测脚本，补充设计偏好、按需加载和精简报告规则。 |
| `skills/easyeda-schematic-review` | [easyeda/easyeda-schematic-review-skill](https://github.com/easyeda/easyeda-schematic-review-skill) · [Apache-2.0](skills/easyeda-schematic-review/LICENSE) | 保留只读审查脚本和报告资源，调整快查、工程分析、完整评审的选择规则，拆分参考文档。 |

本仓库以已安装的六个 Skill 为来源。EasyBoard 随附的[第三方声明](https://github.com/gjjjjjjjjjy/easyboard/blob/6221e1259ba8598bc1a2f08e512027e21e41c1b8/easyboard/skills/third_party/NOTICE.md)记录了 CLI 基线 `c9435a3`、macOS 客户端检测适配（[PR #1](https://github.com/easyeda/easyeda-cli-skill/pull/1)）及原理图审查基线 `9158d0e`。本地安装版包含额外的更新检测与文档修改，可能和上述提交有差异。未收录上游测试目录、EDA 客户端或 EasyBoard 后端。
