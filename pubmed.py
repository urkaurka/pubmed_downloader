import logging

import requests
from lxml import etree as ElementTree

logger = logging.getLogger(__name__)


def search_pubmed(term_in: str, max_nr: int = 20) -> tuple[list[str], int]:
    """Search in PUBMED for term_in and return the number of hits
    and a list of PUBMED doc id"""

    term = term_in.replace(" ", "%20")
    url = "http://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"\
          "db=pubmed"\
          "&retmode=json"\
          f"&retmax={max_nr}"\
          "&sort=relevance"\
          f"&term={term}"
    print(f"{url=}")
    res = requests.get(url)
    if not res.ok:
        logger.error("some problem with initial query")
        return None
    results = res.json()
    return results['esearchresult']['idlist'], results['esearchresult']['count']


def retrieve_articles(ids: list[str]):
    url = f"http://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"\
          "db=pubmed"\
          "&retmode=xml"\
          f"&id={','.join(ids)}"
    res = requests.get(url)
    if not res.ok:
        logger.error("some problem with initial query")
        return None
    tree = ElementTree.fromstring(res.content)
    articles = []
    for pubmed_article in tree.xpath("//PubmedArticle"):
        article_data = {
            'title': pubmed_article.xpath(".//ArticleTitle")[0].text,
            'abstracts': [{'Label': at.attrib.get('Label', 'without Label'),
                           'NlmCategory': at.attrib.get('NlmCategory', 'without NlmCategory'),
                           'text': at.text}
                          for at in pubmed_article.xpath(".//AbstractText")]
        }
        articles.append(article_data)
    return articles
