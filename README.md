# psd-layer-split-rebuild

[![CI](https://github.com/SJLH2004/psd-layer-split-rebuild/actions/workflows/ci.yml/badge.svg)](https://github.com/SJLH2004/psd-layer-split-rebuild/actions/workflows/ci.yml)
![CI coverage](https://img.shields.io/badge/CI-Linux%20%2B%20Windows-informational)
![License](https://img.shields.io/badge/license-MIT-green)

**把一张扁平插画 / 海报拆成「每元素一层、文字可编辑」的 PSD 并重建版面。**

**Turn a flat illustration or poster into a layered PSD where every element is its own layer and
the text is a native, editable Photoshop text layer.**

完整规范（含每条实测坑与验收清单）见 [`SKILL.md`](SKILL.md)。

---

### English overview

This is a **working-method skill** distilled from a real failure: turning three A3 posters
(1254×1881 AI-generated flat images) into layered PSDs with independently editable graphic
elements and native `T` text layers. The first five attempts failed; every rule below was then
verified.

- **Pick a route before you start** — fix content only, re-flow cleared text, or redraw by
  block. Compute the source's real pixel ceiling first: upscaling cannot invent detail.
- **Six layering rules borrowed from Live2D's asset-splitting methodology** — granularity is
  "does it move independently", split with group masks (never rectangular crops), patch on
  new layers, repaint occluded areas, go large-to-small, group results.
- **Two PSD deliverables** — `*_master_t01.psd` (keeps groups + masks) and `*_final_t01.psd`
  (masks applied, one element per layer).
- **Live2D's 12 PSD red lines** (RGB, 8-bit, sRGB, unique layer names, one part one layer,
  masks applied before export, no stray pixels, minimal transparent area, no paths on export).
- **Photoshop automation pitfalls** — `ArtLayer.bounds` is read-only and is a *content* box,
  `app.open()` steals the foreground, `textItem.contents` needs `\r`, transparent regions can't
  be inpainted, `cv2.imread` fails on non-ASCII paths, and more.
- **How to tell a real PSD from a fake one**, and an acceptance checklist.
- **Reusing an earlier full-split PSD across revision rounds** — search the old backups for the one where every element is already independent, back it up first, and if its artwork is stale keep the current master's layers and regroup rather than reverting the picture.

No code, no bundled assets — pure method. The self-test checks structure, the Live2D
attribution, and that no personal paths leak in.

> Methodology reference: the 12 red lines and the "split the minimum necessary parts" /
> "don't forget hidden parts" principles are from Live2D Inc.'s published PSD guidelines
> (https://www.live2d.com/). They are quoted as transferable engineering constraints, not code
> dependencies.

---

## 它解决什么问题

把「已经生成好的扁平图」变成能交付、能返工的工程文件：

- 图形元素各自独立成层，位置不变
- 文字是 Photoshop 原生文字层，双击就能改
- 拼回去与原图基本一致，不出现白块 / 重影

## 一、开工前先判路线（三选一）

| 路线 | 适用 | 代价 | 判断依据 |
|---|---|---|---|
| **A. 只修内容** | 文字本来就对，只改错元素 | 最低 | 文字能否接受不可编辑 |
| **B. 清字重排** | 文字必须全部可编辑 | 中 | 文字区是否在纯纸面上 |
| **C. 按块重绘** | 源图分辨率不够印 | 最高 | 见「画质天花板」 |

**先算画质天花板**：`真实可用像素 = 源图宽 × (成片宽 / 源图宽)`。无论 Lanczos、双三次还是
AI 超分，细节不会凭空长出来。做不到就直说做不到。

## 二、分图的 6 条硬原则（源自 Live2D 素材拆分方法论）

1. **粒度 = 是否需要独立运动**，不是「能不能拆更细」
2. **用「组 + 图层蒙版」拆**，不要用矩形裁切（矩形边界就是白边来源）
3. **修补要新建层**，不许直接改原层
4. **被遮挡的部分要补画**，否则移动时不连贯
5. **从大到小，先拆后补**
6. **拆完按组归拢**

## 三、交付要出两套 PSD

| 文件 | 用途 | 状态 |
|---|---|---|
| `xxx_母版_t01.psd` | 以后还要改 | 保留组结构 + 滤镜，未合并 |
| `xxx_成片_t01.psd` | 交付 / 印刷 / 评审 | 合并、应用蒙版、一元素一层 |

## 四、Live2D 官方 12 条 PSD 红线（绝大多数可迁移）

存储格式 PSD、颜色模式 RGB、8bit/通道、sRGB、不能有同名层、一部件一层、导出前应用蒙版、
不透明度保留/填充丢失、混合模式可识别、检查垃圾像素、避免大片透明区域、删除路径信息。

## 五、Photoshop 自动化实测坑（COM + JSX）

- `ArtLayer.bounds` 是**只读**的，定位只能用 `translate()`
- `bounds` 是**内容包围盒**，不是画布尺寸（全画幅透明层会远小于文档尺寸）
- `app.open()` 抢前台且源文档不会自动关
- 文字层 `kind` 必须在 `add()` 之后设（否则 8177）
- `textItem.contents` 换行只能用 `\r`
- 透明层不能 `cv2.inpaint`（会采到黑像素）
- `cv2.imread` 读中文路径返回 `None`
- 宽高比不同时分轴换算
- `DoJavaScript` 每次是独立作用域

## 六、怎么判断真分层 / 假分层

| 检查项 | 真分层 | 假分层 |
|---|---|---|
| 文字层 | `T` 图标，双击能改 | 位图，改不了 |
| 隐藏文字层 | 文字消失，底下干净 | 底下留残影 |
| 逐层 Solo | 每层只有自己的内容 | 混着别的元素 |
| 图层 bounds | 紧贴内容 | 全画幅、大片透明 |
| 拼回去 | 逐像素接近原图 | 白块 / 黑块 / 重影 |

## 七、明确做不到的事

- ❌ 用超分恢复源图不存在的细节
- ❌ 在没有生图模型的环境里「按块重绘」
- ❌ 一键把位图文字变成字体完全一致的文字层（只能选视觉接近的字体）
- ❌ 保证清字后纸面 100% 无痕
- ❌ 拆分后必然比原图更好看——拼接式重构经常不如原图融合

## 八、媒体 / 依赖说明

| 类别 | 说明 |
|---|---|
| 内置媒体资产 | **无**。仓库不含字体、图片、模型、音频 |
| 字体 | 不依赖特定字体；文档中提到的是系统字体与开源自托管字体（Noto Serif SC / Source Han Serif CN 为 SIL OFL 1.1；STZhongsong / SimSun / Microsoft YaHei / KaiTi 为 Windows 系统字体） |
| 软件 | 需要 Photoshop（实测 24.2 / 2023）与 Python 生态（pywin32、psd-tools、opencv-python） |
| 方法论来源 | Live2D Inc. 官方 PSD 规范（https://www.live2d.com/），作为可迁移约束引用，非代码依赖 |

## 自测

```bash
python selftest.py
```

检查 frontmatter、必备章节、Live2D 方法论归属、无个人路径。不需要 Photoshop。

## 许可

MIT — 见 [LICENSE](LICENSE)。
