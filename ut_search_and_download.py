import logging
import shutil
import argparse
import json
import os
from pathlib import Path

from pubmed import retrieve_articles
from pubmed import search_pubmed

logger = logging.getLogger(__name__)


def extract_from_json_folder(json_folder: Path):
    txt_folder = json_folder / "txt"
    if not txt_folder.exists():
        txt_folder.mkdir()
    for json_file in json_folder.iterdir():
        if not json_file.name.lower().endswith(".json"):
            logger.info("unmanaged file: {json_file}")
            continue
        articles = json.load(json_file.open())
        term = json_file.name.split("-")[1]
        subfolder = txt_folder / term
        if subfolder.exists():
            logger.info(f"delete subdir content {subfolder.name}")
            shutil.rmtree(subfolder)
        subfolder.mkdir()
        for enne, art in enumerate(articles):
            if not art['title'] or not art['abstracts']:
                continue
            file_txt = subfolder / f"doc{enne:03d}.txt"
            with file_txt.open("wt") as so:
                text = f"title: {art['title']}\nabstract: {art['abstracts'][0]['text']}"
                so.write(text)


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

    json_dir = Path("./output")
    if not json_dir.exists():
        json_dir.mkdir()

    json.dump(articles, open(f'output/articles-{results.term}-{results.max_nr}.json', 'w+'))

    extract_from_json_folder(json_dir)
