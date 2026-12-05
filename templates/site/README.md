# 样板网页

这是阶段三自带的一个**样板**，示范一种展示效果，不是必须用的方案。调用者可以直接用、可以改，也可以完全不用，改用自己的展示技能或别的形式。展示的通用流程和规则见 [../../stage3-present.md](../../stage3-present.md)，这里只写这个样板本身。

## 怎么用

- `index.html` 只读同一文件夹里的 `report-data.js`。用这个样板时，把 `index.html` 复制到展示单元的文件夹，再按下面的格式写 `report-data.js`。
- 双击 `index.html` 就能在浏览器里打开，不需要服务器。
- 页面上的"Print as PDF"按钮调用浏览器打印，是得到 PDF 的一种办法；要不要 PDF、要什么样的 PDF，由调用者决定。

## 功能

| 功能 | 选项 | 默认 |
|---|---|---|
| 版本切换（页面顶部最明显的按钮） | 非专业版 / 专业版 | 非专业版 |
| 风格 | Graphite（深色：石墨灰圆角面板、浅色胶囊按钮、浅绿强调色）/ Clinical（浅色，医院门户风格）/ Journal（医学期刊风格，衬线字体） | Graphite |
| 语言 | 数据里有哪些语言就列哪些；只有一种时不显示切换 | `meta.lang`，没写就用数据里的第一种 |
| 字体大小 | 小 / 中 / 大 / 特大 | 中 |
| 打印 | 打开浏览器的打印对话框，可以选"另存为 PDF"。打印时自动用浅色、隐藏控制栏、展开全部内容 | — |

- 中文、日文、韩文自动换成对应的 Noto 字体。
- 样板不带各语言的界面文字。按钮、提示、免责声明由模型按报告语言写进数据的 `ui`；没写的显示样板里的英文底稿。语言名称由浏览器按语言代码显示。
- 读者的选择记在浏览器里；也可以用网址参数指定，例如 `index.html?v=pro&lang=zh-Hans&style=journal&size=l`。
- 切换版本时停在同一节，所以两个版本的章节 `id` 要一致。
- 某个版本缺读者选的语言时，显示默认语言的内容，并在顶部提示"该语言暂无译文"。
- 有些托管平台把网页放在受限的框架里，会禁用打印；这时按钮会提示读者用本地文件打印。

## 数据格式（report-data.js）

```js
window.REPORT = {
  meta: {
    eyebrow, title, subtitle, patient, coverage, footer,  // 字符串，或 { "en": "…", "zh-Hans": "…" }
    generated: "YYYY-MM-DD",
    lang: "zh-Hans"                                     // 默认语言
  },
  references: [                                          // 两个版本共用
    { id: 1, text: "作者. 标题. 期刊. 年份.", url: "https://…",
      note: { lay: { en: "…", "zh-Hans": "…" }, pro: { … } } }   // note 可选
  ],
  versions: {
    lay: { "zh-Hans": { sections: [ … ] }, … },
    pro: { … }
  },
  ui: { "zh-Hans": { lay: "非专业版", pro: "专业版", … } }   // 每种语言一份界面文字，键见下
};
// 语言代码用 BCP 47（en、zh-Hans、zh-Hant、fr、ja、ko、de……）。
// section：{ id, num, title, blocks }，两个版本同一节的 id 要一致。
// block：
//   { type: "p", text }
//   { type: "h3", text }
//   { type: "ul" | "ol", items: [ … ] }      // 列表项是字符串，或 { text, items, type? } 表示嵌套列表
//   { type: "table", caption?, head: [ … ], rows: [[ … ], …] }
//   { type: "callout", tone: "warn" | "info" | "ok", title?, text }   // text 可以是数组
//   { type: "kv", items: [[键, 值], …] }
```

- `references`：编号和原稿里的 [编号] 一致，标题保留原文。页面末尾自动列出参考文献，所以原稿的"参考文献"一节不写进 `sections`。
- 正文里可以用 `**粗体**`、`[3]`（引用第 3 条参考文献）、`[文字](https://网址)`。
- 定向分析没有两个完整版本时：专业版放 `result.md` 的正文，非专业版放它的"非专业摘要"一节，加上结论和"可以问医生的问题"。
- `ui`：数据里的每种语言都写一份，键和 `index.html` 里 `UI.en` 的一样：lay、pro、layHint、proHint、style、graphite、clinical、journal、language、textSize、s、m、l、xl、print、contents、references、noTranslation（含 `{lang}`、`{fallback}`）、disclaimer、patient、coverage、generated、top、skip、version、settings、printedVersion（含 `{v}`）、printHint。免责声明照英文底稿的意思完整写。

## 用这个样板时多检查的几项

1. 两个版本都能切换，切换后停在同一节（样板开了平滑滚动，自动化测试时用 `behavior: "instant"` 滚动并稍等；页面滚下去以后，点工具栏里的小版本按钮 `#version-mini` 来测，点页头的大按钮会先滚回顶部）；
2. 3 种风格、数据里的每种语言、4 种字体大小都正常；界面文字都是报告的语言，没有残留的英文底稿；
3. 打印预览是浅色、没有控制栏、内容完整；
4. 窄屏（375 px、900 px 宽）下没有横向滚动条，宽表格只在自己的框里横向滚动。
