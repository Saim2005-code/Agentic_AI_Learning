from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("tavily_api_key"))

@tool
def web_search(query: str) -> str:
    """Search the web for relevant, recent, and reliable information about a given topic.Use this tool when external information, current updates, recent events, or fact verification is required. Returns relevant search result titles, URLs, and available content snippets."""

    results = tavily.search(query=query,max_results=5)

    out = []

    for r in results['results']:
        out.append(
            f"Title: {r['title']}\n URL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )

    return "\n----\n".join(out)

@tool
def scrape_url(url: str) -> str:
    """
    Scrape a webpage and extract its main readable text content.

    Use this tool when you need to retrieve detailed information
    from a specific webpage or URL, particularly when web search
    results provide a relevant link that requires further inspection.

    Input: A valid webpage URL.
    Returns: The extracted webpage content as clean text.
    """

    try:
        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        downloaded = trafilatura.extract(
            response.text,
            include_links=True,
            include_tables=True
        )

        if not downloaded:
            return f"Unable to extract readable content from {url}"

        return downloaded

    except requests.exceptions.Timeout:
        return "Error: The webpage request timed out."

    except requests.exceptions.RequestException as e:
        return f"Error fetching webpage: {str(e)}"

    except Exception as e:
        return f"Unexpected scraping error: {str(e)}"