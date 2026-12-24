# Photoshop 自动化实测坑（COM + JSX）

> 环境：Windows / PS 24.2 / Python 3.14 / pywin32 / psd-tools / opencv-python

## 坑 1：`ArtLayer.bounds` 是**只读**的

```javascript
l.bounds = [x0,y0,x1,y1];   // ❌ 静默无效，不报错
l.translate(dx, dy);        // ✅ 唯一正确的定位方式
```

## 坑 2：`ArtLayer.bounds` 返回**内容包围盒**，不是画布尺寸 ⭐

带大量透明边的全画幅图层，`bounds` 会远小于文档尺寸。

```javascript
// ❌ 错误：用图层 bounds 判断"要不要缩放"
var w = l.bounds[2] - l.bounds[0];
if (Math.abs(w - docW) > 1) l.resize(100 * docW / w, ...);   // 页面直接炸掉

// ✅ 正确：用文档尺寸判断
var d = app.open(file);
var dw = d.width.as("px"), dh = d.height.as("px");
```

## 坑 3：`app.open()` 会抢前台，且源文档不会自动关

在 A 文档里操作 B 文档的图层，会报错「请求的动作要求目标文档是最前面的文档」。而且一旦报错，`d.close()` 被跳过 → 源文档堆积 → 后面全崩。

```javascript
var d = app.open(new File(path));
var l = null;
try {
    l = d.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
} finally {
    try { d.close(SaveOptions.DONOTSAVECHANGES); } catch (e) {}
}
app.activeDocument = doc;      // ⭐ 必须切回来
```

## 坑 4：文字层 kind 必须在 `add()` 之后设

```javascript
var l = doc.artLayers.add();
l.kind = LayerKind.TEXT;       // 顺序反了报 8177
```

## 坑 5：`textItem.contents` 里换行只能用 `\r`

混用 `\n` 不换行，文字会拉成一行铺满画布。

## 坑 6：透明层上不能 `cv2.inpaint`

透明区 RGB=0，inpaint 会采到黑色，边缘变黑线/黑污。

- 纯纸面上的字 → 暗墨阈值掩膜 + inpaint + 颗粒回叠
- **透明区里的字 → 把 alpha 置 0，让下层透上来**

## 坑 7：`cv2.imread` 读中文路径返回 None

```python
img = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)   # 读
cv2.imencode(".png", img)[1].tofile(path)                            # 写
```

## 坑 8：源图与目标画布**宽高比不同**时必须分轴换算

2:3 的原图（1254×1881）放到 1:√2 的 A3（3508×4961）：

```text
sx = 3508/1254 = 2.7975    sy = 4961/1881 = 2.6374
位置：x*sx, y*sy      字号：size*sy（统一比例，避免文字被横向拉胖）
```

## 坑 9：`DoJavaScript` 每次是独立作用域

函数定义和调用必须在同一个字符串里。

## 坑 10：`import win32com.client`

写 `import win32com.client as win32` 再调 `win32` 会未定义。

## 画质提升的正确写法

```javascript
// PS「保留细节 2.0」，分两段 2× 并联比一步到位更锐
d.resizeImage(UnitValue(2*w,"px"), UnitValue(2*h,"px"), 300, ResampleMethod.PRESERVEDETAILS);
d.resizeImage(UnitValue(4*w,"px"), UnitValue(4*h,"px"), 300, ResampleMethod.PRESERVEDETAILS);
// 再高质缩回目标尺寸（超采样）
d.resizeImage(UnitValue(targetW,"px"), UnitValue(targetH,"px"), 300, ResampleMethod.BICUBICSHARPER);
```

实测边缘能量比单步 Lanczos 高约 **30%**，这是源图信息量的真实上限。

## 坑 11：整段文字（弧形 / 竖排 / 旋转 / 段落框）走 Photoshop 原生能力，别拆单字

Photoshop 一个文字层就支持整段变形、转向、旋转、自动换行——拆成几十个单字层去"摆"弧线是假可编辑（改一字动几十层），验收必打回（PS 24.2 实测，2026-12-24）：

```javascript
var ti = l.textItem;
ti.direction = Direction.VERTICAL;                    // 竖排（整段一个层；换行用 \r）
ti.warpStyle = WarpStyle.ARC; ti.warpBend = 50;       // 16 种变形：arc/arclower/arcupper/arch/bulge/shelllower/
ti.warpDirection = Direction.HORIZONTAL;              //   shellupper/flag/wave/fish/rise/fisheye/inflate/squeeze/twist
ti.tracking = 100;                                    // 字距（-1000~10000）
l.rotate(-15, AnchorPosition.MIDDLECENTER);           // 整段旋转（正=顺时针）；旋转后仍可编辑
l.translate(dx, dy);                                  // 旋转层定位只能用 translate，别用 ti.position
// 段落框（自动换行/换列）：ti.kind = TextType.PARAGRAPHTEXT; ti.position=[x,y]; ti.width=w; ti.height=h;
```

- **变形/旋转会改 bounds 外接框**：`arc bend=50` 让 40pt 6 字的 bounds 从 `101,267,338,305` 变 `76,218,361,301`；转 30° 变 `410,264,628,409`。带变形/旋转的层不要再按墨迹宽高反推字号，字号锁定后按 bounds 左上角平移对齐。
- **`rotate()` 会改写 `ti.position` 语义**：同一坐标「先设 position 再 rotate」与「rotate 后设 position」落点差约 62px（实测）。正确顺序：rotate → 读 bounds → translate(dx, dy)；重放脚本把平移量单独存字段（rotate 之后 translate）。
- **COM 独有坑**：pywin32 里 `ti.Kind = 2`（切段落框）会把 PS 24.2 卡死（须强杀进程）→ 用 `app.DoJavaScript` 走 ExtendScript；COM 设 `WarpStyle/WarpDirection` 必须用数字（`NONE=1, ARC=2 … TWIST=16`，赋 0 报 1226「应为枚举值」），ExtendScript 用枚举名（`Number(WarpStyle.ARC)` 是 NaN）。
- **沿路径文字没有官方脚本 DOM**（TextItem 无路径属性）：脚本能做的是 Warp；真路径文字只能手工。竖排做弧形要把 `warpDirection` 设成 `VERTICAL`，否则会横向鼓出。
