import random
import statistics
from itertools import combinations
from game import Model

def main():
    model = Model()
    rng = random.Random(42)
    vocab = [k for k in sorted(model.vectors) if all("一" <= c <= "龯" for c in k)]
    print("登録語数", len(model.vectors))
    for topic in ["猫","海","学校"]:
        pool = [w for w in vocab if w != topic]
        scores = [model.judge([topic,*rng.sample(pool,2)])["score"] for _ in range(300)]
        print(topic,"300組 最小/中央値/観測最高",*[round(x,4) for x in (min(scores),statistics.median(scores),max(scores))])
    for trio in [("猫","犬","鳥"),("猫","犬","契約"),("猫","契約","銀河")]:
        print(*trio,round(model.judge(trio)["score"],4))
    for candidates in ["犬 鳥 馬 牛", "契約 酸素 銀河 通貨"]:
        scores = [model.judge(["猫",b,c])["score"] for b,c in combinations(candidates.split(),2)]
        print(candidates, "6組 範囲", round(min(scores),4), round(max(scores),4))

if __name__ == "__main__":
    main()
