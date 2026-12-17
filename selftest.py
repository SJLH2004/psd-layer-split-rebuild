#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Self-test —— 确认这份方法论可以安全公开、结构完整。

检查：
  1. SKILL.md 有完整 frontmatter（name / description / whenToUse）
  2. 路由层必备章节都在
  3. 三篇参考文档齐全（Live2D 规则 / PS 自动化坑 / 验收与内容）
  4. Live2D 方法论来源有标注
  5. README 存在且链接 SKILL.md
  6. 没有混入个人路径 / 身份信息
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REQ_SKILL_SECTIONS = [
    "## 一、开工前先判路线",
    "## 二、六条硬原则",
    "## 三、交付两套 PSD",
    "## 四、Photoshop 自动化最致命的 3 个坑",
    "## 五、真假分层判定",
    "## 七、验收",
]
REQ_REFS = [
    "live2d-psd-rules.md",
    "ps-automation-pitfalls.md",
    "qa-and-content.md",
]
FORBIDDEN = ["时间轮回", "许志源", "湖南软件", "C:/Users/", "C:\\Users\\", "E:/ai", "F:/.dsh"]

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

failures = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        failures.append(name)
        print("  FAIL  %s" % name)
        print("        %s" % exc)
    else:
        print("  PASS  %s" % name)


def require(cond, msg):
    if not cond:
        raise AssertionError(msg)


def skill_text():
    with open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8") as fh:
        return fh.read()


def main():
    print("psd-layer-split-rebuild self-test")
    print()

    def t_frontmatter():
        text = skill_text()
        require(text.startswith("---"), "SKILL.md 没有 frontmatter")
        head = text.split("---")[1]
        for key in ("name:", "description:", "whenToUse:"):
            require(key in head, "frontmatter 缺 %s" % key)
        require("name: psd-layer-split-rebuild" in head, "name 不匹配")

    def t_sections():
        text = skill_text()
        missing = [s for s in REQ_SKILL_SECTIONS if s not in text]
        require(not missing, "缺路由章节: %s" % missing)

    def t_refs():
        missing = [r for r in REQ_REFS if not os.path.isfile(os.path.join(ROOT, "references", r))]
        require(not missing, "缺 references: %s" % missing)

    def t_attribution():
        for name in ("SKILL.md", "README.md"):
            text = open(os.path.join(ROOT, name), encoding="utf-8").read()
            require("Live2D" in text, "%s 未标注 Live2D 方法论来源" % name)
        ref = open(os.path.join(ROOT, "references", "live2d-psd-rules.md"), encoding="utf-8").read()
        require("live2d.com" in ref, "live2d-psd-rules.md 缺少 Live2D 官方来源链接")

    def t_readme():
        readme = os.path.join(ROOT, "README.md")
        require(os.path.isfile(readme), "缺 README.md")
        body = open(readme, encoding="utf-8").read()
        require("SKILL.md" in body, "README 未链接 SKILL.md")
        require("媒体" in body or "字体" in body, "README 缺少媒体/字体依赖说明")

    def t_no_personal():
        for name in ("SKILL.md", "README.md"):
            body = open(os.path.join(ROOT, name), encoding="utf-8").read()
            bad = [p for p in FORBIDDEN if p in body]
            require(not bad, "%s 含个人路径/身份信息: %s" % (name, bad))

    check("frontmatter 完整", t_frontmatter)
    check("路由章节齐全", t_sections)
    check("三篇参考文档齐全", t_refs)
    check("Live2D 方法论来源已标注", t_attribution)
    check("README 存在且链接 SKILL.md", t_readme)
    check("无个人路径 / 身份信息", t_no_personal)

    print()
    if failures:
        print("FAILED %d check(s): %s" % (len(failures), ", ".join(failures)))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
