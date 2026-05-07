from ddgs import DDGS
def search(topic):

    results = DDGS().text(topic, max_results=5)
    formatted = ""
    for r in results:
        formatted += f"Title: {r['title']}\nURL: {r['href']}\nSummary: {r['body']}\n\n"
    
    return formatted