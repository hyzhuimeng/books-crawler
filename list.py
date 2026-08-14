import requests
from bs4 import BeautifulSoup
import sqlite3
import re
import pandas as pd

# 配置参数
BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
TIMEOUT = 10

RATING_MAP = {
    "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
}

# 先定义函数
def get_one_page(page_num):
    url = BASE_URL.format(page_num)
    try:
        print(f"正在爬取第 {page_num} 页...")
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        books = soup.select("article.product_pod")
        page_data = []
        for book in books:
            title = book.select_one("h3 a")["title"]
            price_str = book.select_one("p.price_color").text.strip()
            price_match = re.search(r"\d+\.\d+", price_str)
            price = float(price_match.group()) if price_match else 0.0
            rating_tag = book.select_one("p.star-rating")
            rating_word = rating_tag["class"][1]
            rating = RATING_MAP.get(rating_word, 0)
            page_data.append((title, price, rating))
        return page_data
    except Exception as e:
        print(f"第 {page_num} 页爬取出错：{e}")
        return []

# 再初始化数据库
conn = sqlite3.connect("books.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title TEXT,
    price REAL,
    rating INTEGER
)
""")
cursor.execute("DELETE FROM books")
conn.commit()
total_count = 0
# 最后调用函数
for page in range(1, 11):
    page_data = get_one_page(page)
    if page_data:
        cursor.executemany("INSERT INTO books (title, price, rating) VALUES (?, ?, ?)", page_data)
        conn.commit()
        
        total_count += len(page_data)
        print(f"第 {page} 页已成功入库 {len(page_data)} 条，累计插入 {total_count} 条数据")

print(f"\n✅ 前10页爬取与入库全部完成，总计 {total_count} 条图书数据")
# 1. 从数据库读取全部数据到 DataFrame
df = pd.read_sql_query("SELECT * FROM books", conn)

# 2. 查看数据整体信息（行数、字段类型、非空数量）
print("=== 数据基本信息 ===")
df.info()

# 3. 统计每列的缺失值数量
print("\n=== 各列缺失值统计 ===")
print(df.isnull().sum())

# 4. 数值字段的基础描述统计
print("\n=== 数值字段描述统计 ===")
print(df.describe())

# 预览前5行数据
print("\n=== 数据预览（前5行） ===")
print(df.head())
# 1. 按价格降序排列，打印最贵的10本书
print("=== 价格最贵的10本图书 ===")
top10_expensive = df.sort_values(by="price", ascending=False).head(10)
print(top10_expensive[["title", "price", "rating"]])

# 2. 按评分分组，统计每个评分等级的图书数量
print("\n=== 各评分等级图书数量分布 ===")
rating_count = df.groupby("rating")["title"].count().sort_index()
print(rating_count)

# 3. 计算所有图书的平均价格
avg_price = df["price"].mean()
print(f"\n所有图书的平均价格：£{avg_price:.2f}")
# 1. 整理统计报告数据
# 评分分布转为带列名的DataFrame
rating_df = rating_count.reset_index()
rating_df.columns = ["评分等级", "图书数量"]

# 平均价格整理为统计项格式
avg_df = pd.DataFrame({
    "统计项": ["全部图书平均价格"],
    "价格(英镑)": [round(avg_price, 2)]
})

# 2. 导出带两个Sheet的Excel报表
with pd.ExcelWriter("图书数据分析报告.xlsx") as writer:
    # Sheet1：写入全部原始数据
    df.to_excel(writer, sheet_name="原始数据", index=False)
    
    # Sheet2：写入统计报告，分两部分排版
    rating_df.to_excel(writer, sheet_name="统计报告", index=False, startrow=0)
    # 空2行后写入平均价格，排版更清晰
    avg_df.to_excel(writer, sheet_name="统计报告", index=False, startrow=len(rating_df) + 2)

print("📊 图书数据分析报告.xlsx 导出成功，包含「原始数据」和「统计报告」两个Sheet")

# 3. 关闭数据库连接
conn.close()
print("🔌 数据库连接已关闭，项目全部完成")