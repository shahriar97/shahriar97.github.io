import os
import re
import yfinance as yf

# نگاشت نمادهای بورسی به نام فایل‌ها یا کلیدواژه‌های شرکت‌ها
COMPANIES = {
    "ASML": "ASML",
    "TSM": "TSMC",
    "KLAC": "KLA",
    "NVDA": "NVIDIA",
    "AMD": "AMD",
    "INTC": "Intel",
    "AMAT": "Applied Materials",
    "LRCX": "Lam Research"
}

def format_number(num):
    if num is None:
        return "N/A"
    if num >= 1e12:
        return f"${num / 1e12:.2f}T"
    elif num >= 1e9:
        return f"${num / 1e9:.2f}B"
    elif num >= 1e6:
        return f"${num / 1e6:.2f}M"
    return f"${num:,.2f}"

def fetch_metrics(ticker_symbol):
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info
        
        market_cap = info.get("marketCap")
        current_price = info.get("currentPrice") or info.get("regularMarketPrice")
        pe_ratio = info.get("trailingPE") or info.get("forwardPE")
        gross_margins = info.get("grossMargins")
        
        mcap_str = format_number(market_cap) if market_cap else "N/A"
        price_str = f"${current_price:.2f}" if current_price else "N/A"
        pe_str = f"{pe_ratio:.2f}" if pe_ratio else "N/A"
        margin_str = f"{gross_margins * 100:.1f}%" if gross_margins else "N/A"
        
        return {
            "market_cap": mcap_str,
            "price": price_str,
            "pe": pe_str,
            "margin": margin_str
        }
    except Exception as e:
        print(f"Error fetching data for {ticker_symbol}: {e}")
        return None

def generate_markdown_block(ticker_symbol, metrics):
    return (
        "<!-- FINANCIAL_METRICS_START -->\n"
        "| شاخص مالی کلیدی | مقدار زنده | توضیح و تحلیل | وضعیت |\n"
        "| :--- | :--- | :--- | :--- |\n"
        f"| **ارزش بازار (Market Cap)** | `{metrics['market_cap']}` | ابعاد سرمایه بازار جهانی | 🟢 همگام |\n"
        f"| **قیمت لحظه‌ای سهم ({ticker_symbol})** | `{metrics['price']}` | آخرین مظنه معاملاتی | 🟢 زنده |\n"
        f"| **نسبت P/E** | `{metrics['pe']}` | نسبت قیمت به درآمد (ارزش‌گذاری) | 🟢 فعال |\n"
        f"| **حاشیه سود ناخالص** | `{metrics['margin']}` | قدرت قیمت‌گذاری و سودآوری ساخت | 🟢 فعال |\n"
        "<!-- FINANCIAL_METRICS_END -->"
    )

def update_markdown_files():
    tag_pattern = re.compile(
        r"<!--\s*FINANCIAL_METRICS_START\s*-->.*?<!--\s*FINANCIAL_METRICS_END\s*-->",
        re.DOTALL
    )
    
    # جستجو در کل مخزن برای یافتن یادداشت‌های مارک‌داون
    for root, dirs, files in os.walk("."):
        # رد کردن پوشه‌های سیستمی و کش
        if any(p in root for p in [".git", ".github", "node_modules", ".quartz"]):
            continue
            
        for file in files:
            if not file.endswith(".md"):
                continue
                
            file_path = os.path.join(root, file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                
            # اگر تگ را در فایل پیدا کردیم
            if "<!-- FINANCIAL_METRICS_START -->" in content:
                print(f"Found metrics tag in: {file_path}")
                # تشخیص دهیم فایل مربوط به کدام شرکت است
                matched_ticker = None
                for ticker, keyword in COMPANIES.items():
                    if keyword.lower() in file.lower() or keyword.lower() in root.lower():
                        matched_ticker = ticker
                        break
                
                # پیش‌فرض ASML اگر تشخیصی داده نشد
                if not matched_ticker:
                    matched_ticker = "ASML"
                    
                print(f"Fetching live metrics for {matched_ticker}...")
                metrics = fetch_metrics(matched_ticker)
                
                if metrics:
                    replacement = generate_markdown_block(matched_ticker, metrics)
                    new_content = tag_pattern.sub(replacement, content)
                    
                    if new_content != content:
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(new_content)
                        print(f"✅ Successfully updated {file_path} with {matched_ticker} metrics!")

if __name__ == "__main__":
    update_markdown_files()
