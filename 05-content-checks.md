# 05　数字一样，内容就对了吗？

[在线试验](https://isbenny.github.io/benny-skills/) · [校对实现](https://github.com/isbenny/benny-skills/blob/main/skills/benny-numbers/scripts/numbers.js) · [回归测试](https://github.com/isbenny/benny-skills/blob/main/test.js)

库存案例里，汇总差额是 38 件，逐项补足需要 45 件。改写成口播时，如果误写成 54 件，读起来依然很顺。怎样在发布前把问题指出来？

## 先做一件能验证的小事

提取常用阿拉伯数字和单位，统一全角字符、小数末尾零和千分位分隔符。以数值加单位为键，把出现的行号存在 Map 里。比较两份稿件各自多出了哪些键。一个数出现两次，提示中保留两处行号。

| 原稿 | 改写 | 实际结果 |
| --- | --- | --- |
| 补 45 件 | 补 54 件 | 新增 54 件，遗漏 45 件 |
| 增长 8% | 增长 8 个百分点 | 两个单位不同，需复核 |
| A 店 3 件，B 店 4 件 | A 店 4 件，B 店 3 件 | 没有发现差异，归属对调未检出 |

第三行是故意保留的能力边界。工具只适合提示复核点。若要判断归属，还需要门店、时期和指标的关联关系。

## 重跑

在 [Benny Skills](https://github.com/isbenny/benny-skills) 仓库根目录运行，Node.js 18+，无需联网。

```sh
node --test test.js
node skills/benny-numbers/scripts/numbers.js examples/stock.md examples/rewrite.md
```

后一条预期退出码为 2。第 1、8 行出现 54 件，原稿同两行的 45 件被遗漏。浏览器使用同一个函数，可粘贴两段文字重试。此处测试只涉及固定的虚构稿件，没有测量模型改错数字的频率。
