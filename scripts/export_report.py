"""Build the two handoff files from the same results the browser displays."""

import json
import os
from html import escape
from pathlib import Path
from subprocess import check_output
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


ROOT = Path(__file__).resolve().parents[1]
HEADERS = ('订单号', '商品', '应付（元）', '实付（元）', '应付减实付（元）', '付款流水号', '核对结果')


def rows_for(report):
    for row in report['rows']:
        yield (
            row['orderId'], row['item'], row['expected'] / 100,
            row['paid'] / 100 if row['paymentRef'] else None,
            row['difference'] / 100, row['paymentRef'], row['status'],
        )


def save_excel(report, rows, destination):
    book = Workbook()
    sheet = book.active
    sheet.title = '采购对账'
    sheet.append((f"{report['batch']} 组 · 采购对账练习（虚拟数据）",))
    sheet.append(('采购订单笔数', report['orderCount'], '付款流水笔数', report['paymentCount'], '差异订单笔数', report['mismatchCount']))
    sheet.append(HEADERS)
    for row in rows:
        sheet.append(row)
    sheet.append(('合计', None, f'=SUM(C4:C{sheet.max_row})', f'=SUM(D4:D{sheet.max_row})', f'=SUM(E4:E{sheet.max_row})'))
    sheet.merge_cells('A1:G1')
    for index in (1, 3):
        for cell in sheet[index]:
            cell.fill = PatternFill('solid', fgColor='234F40')
            cell.font = Font(bold=True, color='FFFFFF')
            cell.alignment = Alignment(vertical='center')
    for column, width in zip('ABCDEFG', (17, 17, 16, 16, 20, 18, 18)):
        sheet.column_dimensions[column].width = width
    for row in sheet.iter_rows(min_row=4, min_col=3, max_col=5):
        for cell in row:
            cell.number_format = '#,##0.00;[Red](#,##0.00);0.00'
    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = 'C4'
    sheet.auto_filter.ref = f'A3:G{sheet.max_row - 1}'
    book.save(destination)


def save_html(report, rows, destination):
    headers = ''.join(f'<th scope="col">{escape(value)}</th>' for value in HEADERS)
    body = ''.join('<tr>' + ''.join(
        f'<td>{value:.2f}</td>' if isinstance(value, float)
        else f'<td>{escape(str(value)) if value is not None else "—"}</td>'
        for value in row
    ) + '</tr>' for row in rows)
    destination.write_text(f'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>采购对账报告</title>
<style>body{{font:16px/1.6 system-ui;color:#182b26;margin:40px auto;padding:0 16px;max-width:860px}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #d1dace;text-align:left;padding:8px;white-space:nowrap}}th{{background:#edf3ec}}.table{{overflow:auto}}</style>
<h1>{report['batch']} 组采购对账报告</h1>
<p>虚拟数据 · 按订单号匹配 · 采购订单 {report['orderCount']} 笔 · 付款流水 {report['paymentCount']} 笔</p>
<p><strong>差异 {report['mismatchCount']} 笔，应付减实付 ¥{report['difference'] / 100:.2f}</strong></p>
<div class="table"><table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></div>
</html>''', encoding='utf-8')


if __name__ == '__main__':
    batch = sys.argv[1] if len(sys.argv) > 1 else 'A'
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'output'
    raw = check_output(
        ['node', '-e', "console.log(JSON.stringify(require('./docs/reconciliation.js').reconcile(process.argv[1])))", batch],
        cwd=ROOT,
    )
    report = json.loads(raw)
    rows = tuple(rows_for(report))
    output.mkdir(exist_ok=True, parents=True)
    save_excel(report, rows, output / f'reconciliation-{batch}.xlsx')
    save_html(report, rows, output / f'reconciliation-{batch}.html')
    summary = f"{batch} 组 · {report['orderCount']} 笔采购订单 · {report['mismatchCount']} 笔差异 · 应付减实付 ¥{report['difference'] / 100:.2f}"
    print(summary)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a', encoding='utf-8') as target:
            target.write(f"## 对账结果\n\n{summary}\n\n在本页 Artifacts 区域下载 Excel 和 HTML。\n")
