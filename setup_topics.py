"""Build the prompt vocabulary from JMdict headwords and local vectors."""
import gzip
import re
import sqlite3
import unicodedata
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
URL = "https://www.edrdg.org/pub/Nihongo/JMdict_e.gz"

def main():
    with sqlite3.connect(ROOT / "vectors.sqlite") as db:
        vocab = {word for (word,) in db.execute("SELECT word FROM vectors")}
    topics = set()
    with urlopen(URL, timeout=60) as response, gzip.GzipFile(fileobj=response) as stream:
        for _, entry in ET.iterparse(stream):
            if entry.tag != "entry":
                continue
            parts = [pos.text or "" for pos in entry.findall("sense/pos")]
            independent = any(p.startswith(("noun (common)", "adjective (keiyoushi)", "Godan verb", "Ichidan verb", "adjectival nouns")) for p in parts)
            if independent:
                forms = entry.findall("k_ele") or entry.findall("r_ele")
                for form in forms:
                    text = form[0].text
                    if (text in vocab and re.search(r"[ぁ-ゖァ-ヺ一-鿿]", text)
                            and text == unicodedata.normalize("NFKC", text)):
                        topics.add(text)
            entry.clear()
    if len(topics) < 1000:
        raise ValueError("辞書形式またはモデルの語彙を確認してください。")
    tmp = ROOT / "topics.txt.tmp"
    tmp.write_text("\n".join(sorted(topics))+"\n", encoding="utf-8")
    tmp.replace(ROOT / "topics.txt")
    print("出題対象", len(topics))

if __name__ == "__main__":
    main()
