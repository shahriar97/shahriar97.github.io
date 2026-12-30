import os
import re
import yfinance as yf
from datetime import datetime
import pytz

# مشخصات و نگاشت شرکت‌ها
COMPANY_METRICS = {
    'NVDA': {'name': 'NVIDIA', 'file_name': 'NVIDIA.md', 'slug': 'NVIDIA.md', 'country': '🇺🇸 آمریکا', 'gm': '75.1%', 'rd': '11.8%', 'sector': 'Fabless / GPU & AI'},
    'TSM': {'name': 'TSMC', 'file_name': 'TSMC.md', 'slug': 'TSMC', 'country': '🇹🇼 تایوان', 'gm': '54.3%', 'rd': '8.2%', 'sector': 'Foundry / Manufacturing'},
    'AVGO': {'name': 'Broadcom', 'file_name': 'Broadcom.md', 'slug': 'Broadcom', 'country': '🇺🇸 آمریکا', 'gm': '62.5%', 'rd': '14.5%', 'sector': 'Fabless / Networking & AI'},
    'ASML': {'name': 'ASML', 'file_name': 'ASML.md', 'slug': 'ASML.md', 'country': '🇳🇱 هلند', 'gm': '51.3%', 'rd': '15.1%', 'sector': 'WFE / Lithography'},
    'AMD': {'name': 'AMD', 'file_name': 'AMD.md', 'slug': 'AMD', 'country': '🇺🇸 آمریکا', 'gm': '50.2%', 'rd': '23.4%', 'sector': 'Fabless / CPU & GPU'},
    'QCOM': {'name': 'Qualcomm', 'file_name': 'Qualcomm.md', 'slug': 'Qualcomm', 'country': '🇺🇸 آمریکا', 'gm': '56.1%', 'rd': '22.3%', 'sector': 'Fabless / Mobile & SoC'},
    'AMAT': {'name': 'Applied Materials', 'file_name': 'Applied Materials.md', 'slug': 'Applied Materials.md', 'country': '🇺🇸 آمریکا', 'gm': '47.4%', 'rd': '11.2%', 'sector': 'WFE / Deposition & Etch'},
    'TOELY': {'name': 'Tokyo Electron', 'file_name': 'Tokyo Electron (TEL).md', 'slug': 'Tokyo Electron (TEL)', 'country': '🇯🇵 ژاپن', 'gm': '45.8%', 'rd': '11.5%', 'sector': 'WFE / Track & Thermal'},
    'LRCX': {'name': 'Lam Research', 'file_name': 'Lam Research.md', 'slug': 'Lam Research', 'country': '🇺🇸 آمریکا', 'gm': '48.0%', 'rd': '11.8%', 'sector': 'WFE / Etch & Clean'},
    'INTC': {'name': 'Intel', 'file_name': 'Intel.md', 'slug': 'Intel.md', 'country': '🇺🇸 آمریکا', 'gm': '39.2%', 'rd': '30.1%', 'sector': 'IDM / Processors'}
}

def format_market_cap(cap):
    if not cap: return "—"
    if cap >= 1e12: return f"${cap / 1e12:.2f}T"
    elif cap >= 1e9: return f"${cap / 1e9:.1f}B"
    return f"${cap:,.0f}"

def fetch_data():
    data = {}
    for ticker, meta in COMPANY_METRICS.items():
        try:
            t = yf.Ticker(ticker)
            info = t.info
            price = info.get('currentPrice') or info.get('regularMarketPrice') or 0.0
            cap = info.get('marketCap') or 0
            pe = info.get('trailingPE')
            data[ticker] = {
                'ticker': ticker, 
                'name': meta['name'], 
                'file_name': meta['file_name'],
                'slug': meta['slug'],
                'country': meta['country'], 
                'price': f"${price:.2f}",
                'market_cap': format_market_cap(cap), 
                'pe': f"{pe:.1f}" if pe else "—",
                'gm': meta['gm'], 
                'rd': meta['rd'], 
                'sector': meta['sector'], 
                'raw_cap': cap
            }
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")
    return data

def generate_dashboard_table(data_dict):
    tz = pytz.timezone('Asia/Tehran')
    now = datetime.now(tz).strftime('%Y-%m-%d %H:%M')
    
    sorted_items = sorted(data_dict.values(), key=lambda x: x['raw_cap'], reverse=True)
    
    lines = [
        f"> [!INFO] **سیستم مانیتورینگ خودکار داده‌های مالی و بنیادی**",
        f"> این داشبورد وضعیت مالی، بازدهی و شدت نوآوری غول‌های زنجیره ارزش نیمه‌هادی را مانیتور می‌کند.",
        f"> **آخرین وضعیت همگام‌سازی:** بروزرسانی خودکار فعال است ({now} به وقت تهران)\n",
        f"### جدول مقایسه شرکت‌های شاخص زنجیره ارزش\n",
        f"| رتبه | شرکت | نماد | کشور | ارزش بازار | قیمت ($) | نسبت P/E | حاشیه سود ناخالص | سهم R&D از درآمد | بخش زنجیره ارزش |",
        f"| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
    ]
    
    for rank, item in enumerate(sorted_items, 1):
        link = f"<a href='/{item['slug']}'>{item['name']}</a>"
        lines.append(f"| {rank} | {link} | `{item['ticker']}` | {item['country']} | {item['market_cap']} | {item['price']} | {item['pe']} | {item['gm']} | {item['rd']} | {item['sector']} |")
    
    return "\n".join(lines)

def make_company_metric_block(item, sync_time):
    return (
        f"<!-- FINANCIAL_METRICS_START -->\n"
        f"> [!INFO] **داده‌های زنده مالی (همگام‌سازی خودکار)**\n"
        f"> - **ارزش بازار (Market Cap):** {item['market_cap']}\n"
        f"> - **قیمت هر سهم:** {item['price']}\n"
        f"> - **نسبت قیمت به درآمد (P/E Trailing):** {item['pe']}\n"
        f"> - **حاشیه سود ناخالص (Gross Margin):** {item['gm']}\n"
        f"> - **سهم تحقیق و توسعه از درآمد (R&D / Revenue):** {item['rd']}\n"
        f"> - *وضعیت:* بروزرسانی خودکار فعال ({sync_time} به وقت تهران)\n"
        f"<!-- FINANCIAL_METRICS_END -->"
    )

def update_all_files():
    notes_dir = 'src/site/notes'
    data_dict = fetch_data()
    if not data_dict: 
        print("No data received.")
        return
    
    tz = pytz.timezone('Asia/Tehran')
    now = datetime.now(tz).strftime('%Y-%m-%d %H:%M')
    
    dashboard_table = generate_dashboard_table(data_dict)
    
    file_to_ticker = {}
    for ticker, info in data_dict.items():
        base_name = info['file_name'].lower().replace('.md', '')
        file_to_ticker[base_name] = ticker

    for root, _, files in os.walk(notes_dir):
        for f in files:
            if not f.endswith('.md'):
                continue
            path = os.path.join(root, f)
            try:
                with open(path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                modified = False
                
                # ۱. بروزرسانی جدول داشبورد
                if 'جدول مقایسه شرکت‌های شاخص زنجیره ارزش' in content or 'جدول مقایسه شرکتهای شاخص زنجیره ارزش' in content:
                    pattern = r'(> \[!INFO\][\s\S]*?)(?=\n### 🗺|\n### راهنما|$)'
                    if re.search(pattern, content):
                        content = re.sub(pattern, dashboard_table + "\n\n", content)
                        modified = True
                        print(f"Dashboard updated: {path}")

                # ۲. بروزرسانی بلوک مالی در صفحات اختصاصی شرکت‌ها
                clean_f = f.lower().replace('.md', '')
                matched_ticker = file_to_ticker.get(clean_f)
                
                if matched_ticker and matched_ticker in data_dict:
                    item = data_dict[matched_ticker]
                    company_block = make_company_metric_block(item, now)
                    marker_pattern = r'<!-- FINANCIAL_METRICS_START -->[\s\S]*?<!-- FINANCIAL_METRICS_END -->'
                    if re.search(marker_pattern, content):
                        content = re.sub(marker_pattern, company_block, content)
                        modified = True
                        print(f"Company profile updated ({matched_ticker}): {path}")

                if modified:
                    with open(path, 'w', encoding='utf-8') as file:
                        file.write(content)

            except Exception as err:
                print(f"Error processing {path}: {err}")

if __name__ == '__main__':
    update_all_files()
