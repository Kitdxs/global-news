# global-news

定时抓取全球要闻：GitHub Actions 每 15 分钟运行一次（也可手动触发），用 feedparser 读取公开 RSS、用 trafilatura 抽取正文，结果提交到 data/news.json。

## 分类与来源

来源配置在 sources.json，包含欧美娱乐、黑料、国际、科技、亚洲、时尚多类公开 RSS。

> 注意：黑料类（Page Six、TMZ 等八卦爆料）在输出中标记 unverified: true，未经核实，仅供参考，请勿当作事实传播。

## 文件

- fetch_news.py：抓取脚本（每源最多 10 条，前 3 条抽取正文，可用环境变量 MAX_PER_SOURCE / EXTRACT_PER_SOURCE 调整）
- sources.json：来源列表（name / category / url / unverified）
- requirements.txt：feedparser、trafilatura
- .github/workflows/news.yml：每 15 分钟 + 手动触发，抓取后自动提交 data/news.json
- data/news.json：最新抓取结果（generated_at / count / errors / items）

## 本地运行

    pip install -r requirements.txt
    python fetch_news.py

## 手动触发

仓库 Actions 页 → Fetch global news → Run workflow。
