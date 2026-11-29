# 采购对账练习

两组虚拟订单与付款流水。同一套核对逻辑可以在网页上试玩，也可以让 GitHub Actions 生成 Excel 和 HTML。

| 玩法 | 操作 | 得到什么 |
| --- | --- | --- |
| GitHub Pages | [打开试玩页](https://qshanx.github.io/github-reconciliation-lab/)，选 A 组，点「开始核对」 | 一张点开就能操作的网页。A 组有 2 笔差异，差额 ¥74.00。B 组全平。 |
| 仓库模板 | 在[仓库首页](https://github.com/qshanx/github-reconciliation-lab)点击 **Use this template → Create a new repository** | 自己的一份项目，含网页、虚拟数据和报表工作流。要给新仓库发布试玩页，在 **Settings → Pages** 选 **GitHub Actions**，再运行「发布试玩网页」。 |
| GitHub Actions | 在自己那份仓库打开 **Actions → 生成采购对账报告 → Run workflow**，选 A 或 B | 一条运行记录，摘要显示笔数和差额。在 **Artifacts** 下载 Excel 和 HTML。 |

A 组中 `PO-103` 应付 ¥240、实付 ¥220，`PO-104` 应付 ¥54、缺付款流水。按订单号逐笔匹配，差额合计 ¥74。

## 本地运行

直接打开 `docs/index.html` 可试玩。生成报告需要 Node.js 和 Python。

```sh
python3 -m pip install openpyxl==3.1.5
python3 scripts/export_report.py A output
```

这些单据是教学样例。每张订单最多一笔付款，样例覆盖金额不符和缺付款流水。
