# drawing-diagrams

[English](README.md) · [中文](README.zh-CN.md)

一个 agent skill：把一个核实过的流程画成紧凑的解释性图，交付可编辑的 SVG 和 PNG。适合幻灯片里的流程图、文章配图、分享帖、SOP 和决策文档。

它让 agent 先读真实来源，写一份账本（阅读目标、每条箭头的出处、省略了什么），用一个小的确定性渲染器出图，交付前自己把导出的图看一遍。渲染器只管几何和检查，意思的判断留给模型和读者。图里的文字跟着提问的语言走。

## 怎么做

![一张图怎么从来源变成成品](assets/how-it-works.zh.png)

## 适用范围

擅长一张回答一个问题的解释性图：流程、状态、层级、对比、小型关系图，十来个节点以内，放幻灯片、文章、帖子或 SOP。

不适合架构图、时序图、ER 和数据模型、状态很多的状态机，也不适合想用一张图回答好几个问题的业务全景图。这些请用 [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)：54 种图型模板、可换品牌的样式和几何检查。本 skill 就是从它收窄而来，agent 遇到这类需求会直接说明并指过去，而不是把复杂系统硬塞进一张紧凑的图里。

## 安装

任何能读 `SKILL.md` 目录的 agent（Claude Code、Codex、Cursor 等）：

```bash
npx skills@latest add zlgan-spec/drawing-diagrams
```

或者直接把目录拷过去：

```bash
git clone https://github.com/zlgan-spec/drawing-diagrams.git ~/.claude/skills/drawing-diagrams
```

这条是 Claude Code 的例子。把 `~/.claude/skills` 换成你的 agent 读 skill 的目录：Codex 是 `~/.agents/skills`，其他工具按各自的配置。

导出 PNG 需要 Python 3.10+ 和本机的 Chrome 或 Chromium；没有浏览器用 `--svg-only`。不需要账号，不联网。

## 用法

像跟同事说话一样提需求："把这个发布流程画出来""给入职流程加张示意图""画个流程图"。agent 会先定读者和目标，对着来源核实每条关系，写场景文件，渲染，最后把 PNG、SVG、场景文件和没跑的检查一起交回来。

```bash
python3 scripts/render.py scene.json --out /absolute/path/name-v1
```

`assets/example.json` 是一份完整的场景，可以照着改；`scripts/test_render.py` 跑渲染器的回归测试。

共用视觉参数集中在 `assets/visual-tokens.json`。渲染器直接读取，自定义 SVG 沿用；内容取舍和布局仍按读图目标决定。

## 由什么组成

![仓库里的东西如何配合](assets/what-is-inside.zh.png?v=4)

## 出处与许可

改编自 [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)（MIT），有意改掉的地方列在 `references/diagram-types.md`。视觉探索的做法参考了 `references/playgrounds.md` 里的受控比较思路。「黑灰加一个强调色」配色、存储容器、行标注、证据卡片和读图说明，借鉴自 [mksglu/context-mode](https://github.com/mksglu/context-mode) 的 README 配图，规则是重新写的，没有复制代码或图。

MIT 许可，见 `LICENSE`。
