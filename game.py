from array import array
import argparse
import json
from pathlib import Path
import random
import sqlite3
import unicodedata
from geometry import triangle

ROOT = Path(__file__).resolve().parent

class Model:
    def __init__(self, path=ROOT / "vectors.sqlite"):
        if not path.is_file():
            raise ValueError("モデルがありません。python3 setup_model.py を実行してください。")
        db = sqlite3.connect(path)
        try:
            self.vectors = dict(db.execute("SELECT word,value FROM vectors"))
        finally:
            db.close()
        topic_file = ROOT / "topics.txt"
        if not topic_file.is_file():
            raise ValueError("出題辞書がありません。python3 setup_topics.py を実行してください。")
        self.topics = tuple(w for w in topic_file.read_text(encoding="utf-8").splitlines()
                            if w in self.vectors)
        if len(self.topics) < 2:
            raise ValueError("出題できる日本語の登録語が不足しています。")

    def judge(self, words):
        keys = [unicodedata.normalize("NFKC", w.strip()) for w in words]
        if len(keys) != 3 or not all(keys):
            raise ValueError("すべての単語を入力してください。")
        if len(set(keys)) < 3:
            raise ValueError("三つの異なる単語を選んでください。")
        for key in keys:
            if key not in self.vectors:
                raise ValueError(f"「{key}」は未登録です。別の表記や単語を試してください。")
        return dict(words=keys, **triangle(array("f",self.vectors[k]) for k in keys))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("words", nargs="*")
    args = parser.parse_args()
    model = Model()
    if args.words:
        print(json.dumps(model.judge(args.words), ensure_ascii=False))
    else:
        topic = random.choice(model.topics)
        best = 0
        while True:
            try:
                line = input(f"お題「{topic}」｜二語を空白区切りで入力（空行で終了）> ")
                if not line.strip():
                    break
                result = model.judge([topic, *line.split()])
                best = max(best, result["score"])
                print(f"体積 {result['volume']:.6f}　得点 {result['score']:.4f}　最高 {best:.4f}")
            except ValueError as error:
                print(error)
            except EOFError:
                break
