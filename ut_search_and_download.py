import logging
import argparse
import json
import os

from pubmed import retrieve_articles
from pubmed import search_pubmed

logger = logging.getLogger(__name__)


if __name__ == '__main__':
    logging.basicConfig(format="%(asctime)s %(levelname)s [PID: %(process)d - %(filename)s %(funcName)s] - %(message)s",
                        level=logging.INFO)
    logger.info('start')
    description = 'utility for retrieve_articles from PUBMED'
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('-n', action="store", dest="max_nr", type=int, default=20)
    parser.add_argument('term', action="store")
    results = parser.parse_args()

    idlist, nr_hits = search_pubmed(results.term, results.max_nr)

    logger.info(f"{len(idlist)=} / {nr_hits=}")

    articles = retrieve_articles(idlist)

    if not os.path.exists('output/'):
        os.mkdir('output')
        
    json.dump(articles, open(f'output/articles-{results.term}-{results.max_nr}.json', 'w+'))
