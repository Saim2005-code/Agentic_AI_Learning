from MARS_SRC.tools.tool import web_search, scrape_url
from rich import print

out = web_search.invoke("Latest news on AI")

result = scrape_url.invoke("https://paperhighway.online/artificial-intelligence-news-today-what-is-happening-in-ai-right-now")

print(result)