# price_data.csv -> price_history.xlsx (GitHub Actions에서 자동 실행)
import csv
from collections import OrderedDict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

rows = []
with open('price_data.csv', newline='', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['date'] and r['price']:
            rows.append((r['date'], int(r['price']),
                         int(r['farmer']) if r.get('farmer', '').strip() else None,
                         int(r['dealer']) if r.get('dealer', '').strip() else None))
rows.sort()

wb = Workbook()
head_fill = PatternFill('solid', fgColor='0F7A5F')
head_font = Font(bold=True, color='FFFFFF')

def style_header(ws, widths):
    for c in ws[1]:
        c.fill, c.font = head_fill, head_font
        c.alignment = Alignment(horizontal='center')
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'A2'

ws = wb.active
ws.title = '일별단가'
ws.append(['날짜', '전국평균(원/kg)', '농가 인정단가', '거래처 인정단가', '전일대비'])
prev = None
for d, p, fa, de in rows:
    ws.append([f'{d[:4]}-{d[4:6]}-{d[6:]}', p, fa, de, (p - prev) if prev else None])
    prev = p
for row in ws.iter_rows(min_row=2, min_col=2, max_col=5):
    for c in row:
        c.number_format = '#,##0;-#,##0'
style_header(ws, [14, 16, 16, 16, 12])

ws2 = wb.create_sheet('월별평균')
ws2.append(['연월', '평균단가(원/kg)', '영업일수', '전월대비'])
months = OrderedDict()
for d, p, _, _ in rows:
    months.setdefault(d[:6], []).append(p)
prev = None
for ym, v in months.items():
    avg = int(sum(v) / len(v))
    ws2.append([f'{ym[:4]}-{ym[4:]}', avg, len(v), (avg - prev) if prev else None])
    prev = avg
for row in ws2.iter_rows(min_row=2, min_col=2, max_col=4):
    for c in row:
        c.number_format = '#,##0;-#,##0'
style_header(ws2, [12, 16, 10, 12])

wb.save('price_history.xlsx')
print(f'price_history.xlsx 생성: 일별 {len(rows)}건, 월별 {len(months)}건')
