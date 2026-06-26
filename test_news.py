from agents.news_agent import NewsAgent

agent = NewsAgent()

result = agent.fetch_news(
    "RELIANCE.NS",
    "Reliance Industries"
)

print(f"Headlines Found: {result['count']}")

for news in result["headlines"][:3]:
    print(news["title"])