"""Extract the first 60,000 entries of the official Japanese fastText vectors."""
from array import array
import gzip
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/cc.ja.300.vec.gz"

def main():
    with TemporaryDirectory(dir=ROOT) as tmp:
        path = Path(tmp) / "vectors.sqlite"
        db = sqlite3.connect(path)
        try:
            with urlopen(URL, timeout=90) as response, gzip.GzipFile(fileobj=response) as stream:
                total, dim = map(int, stream.readline().split())
                if dim != 300 or total < 60000:
                    raise ValueError("Unexpected fastText header")
                db.execute("CREATE TABLE vectors(word TEXT PRIMARY KEY, value BLOB NOT NULL)")
                for _ in range(60000):
                    word, *values = stream.readline().decode().split()
                    if len(values) != dim:
                        raise ValueError("Unexpected vector dimension")
                    db.execute("INSERT OR IGNORE INTO vectors VALUES (?,?)",
                               (word, array("f", map(float, values)).tobytes()))
                db.commit()
        finally:
            db.close()
        path.replace(ROOT / "vectors.sqlite")

if __name__ == "__main__":
    main()
