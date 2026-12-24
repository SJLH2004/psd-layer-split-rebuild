# Changelog

## v1.2.0 — 2026-12-24

- **`references/ps-automation-pitfalls.md` 新增「坑 11：整段文字（弧形 / 竖排 / 旋转 / 段落框）走 Photoshop 原生能力，别拆单字」**：Warp 16 种样式 + `warpBend`/`warpDirection`、`tracking`、`lay.rotate(角度, MIDDLECENTER)` 后必须 `translate`（`rotate()` 改写 `ti.position` 语义，实测同坐标差约 62px）、段落框 `TextType.PARAGRAPHTEXT`（COM `ti.Kind=2` 卡死 PS 24.2，须走 ExtendScript）、COM 枚举数字表（`WarpStyle` NONE=1, ARC=2 … TWIST=16，0 报 1226）、沿路径文字无官方脚本 DOM；变形/旋转会改 bounds 外接框、带形态层禁按宽高反推字号。数据来自 PS 24.2 实测（与 psd-native-text-kit v1.4.0 同批探针）。
- `SKILL.md` 第四节补一条「整段文字别拆单字」摘要并指向坑 11。

## v1.1.0 — 2026-12-24

- **新增「多轮改版：先找旧版全元素独立 PSD」**：先检索旧备份确认全拆版 → 改前完整备份 → 若旧版画面过时以当前定稿为母版保独立层并重排分组（不直接套旧画面）→ 说明取舍。
- `SKILL.md` frontmatter 把 `whenToUse` 并入 `description`（`whenToUse` 不是规范允许的 frontmatter 字段），自检同步调整。
## v1.0.0 — 2026-12-17

首次公开。

- `SKILL.md` —— 插画分层与重建作业规范：三选一路线判定（含画质天花板计算）、
  分图 6 条硬原则（源自 Live2D 素材拆分方法论）、双 PSD 交付
  （`_母版_t01` / `_成片_t01`）、Live2D 官方 12 条 PSD 红线、Photoshop COM/JSX
  自动化实测坑、真假分层判定表、内容硬伤清单、能力边界声明。
- `selftest.py` —— frontmatter / 章节 / Live2D 归属 / 个人路径检查。
