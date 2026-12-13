# 言葉で最大化しろ！

「ゲームを始める」から二語を入力します。登録語にはチェック、未登録語には×が表示されます。原点と正規化した三語で作る四面体の体積がそのまま得点です。三方向が直交すると最大の1/6、同一平面に収まると0になります。ランキングはブラウザごとに上位10組を保存します。

WSLでこのフォルダから python3 server.py を実行し、http://localhost:8744 を開きます。

## 実行環境とモデル

Python 3.10 以上の標準ライブラリとモダンブラウザを使用。外部パッケージ不要。vectors.sqlite がない場合は python3 setup_model.py を一度実行してください。取得後はネット接続不要。モデルファイルはGit管理対象外です。

日本語の Wikipedia と Common Crawl で事前学習された fastText の cc.ja.300.vec.gz から、頻度順先頭60,000語の300次元ベクトルを抽出し、float32として保存しています。日本語一般語を扱え、必要な語数だけを取得できるため採用しました。入力はNFKC正規化後に完全一致で検索し、未登録語は表示して再入力を求めます。

配布元 https://fasttext.cc/docs/en/crawl-vectors.html 。E. Grave, P. Bojanowski, P. Gupta, A. Joulin, T. Mikolov, *Learning Word Vectors for 157 Languages*, 2018。抽出したモデルにも CC BY-SA 3.0 が適用されます。 https://creativecommons.org/licenses/by-sa/3.0/

## 確認

python3 -m unittest -v で正規化、直交・退化配置、描画座標との整合性を確認できます。

## お題の抽選

topics.txt は EDRDG の JMdict の見出し表記のうち、一般名詞・動詞・形容詞などの所定の品詞を持つ項目と、収録モデルの語彙との共通部分です。モデル取得後に python3 setup_topics.py で再生成できます。回答欄はモデルの全語彙を照合します。
辞書の出典：Electronic Dictionary Research and Development Group, JMdict, https://www.edrdg.org/wiki/index.php/JMdict-EDICT_Dictionary_Project 。辞書由来の一覧は CC BY-SA 4.0 で提供します。

## 得点分布の実験

モデル取得後に `python3 experiment.py` で再現できます。乱数シード42で漢字のみの語から各お題につき300組を抽出しました。[実行結果](results.txt)では「猫」の中央値は0.1602で、理論上限の約96%です。この条件では無作為に選んでも得点が上限付近に集まり、差が読み取りにくい点が課題です。
