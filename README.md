# md2html4lec

大学などの教育機関で、授業資料を作るとき、Markdownで記述したファイルを、このスクリプトに通すことでシングルHTMLファイルを出力できます。

出力されるものには、以下のものが付きます。

- Pygmentsによるシンタックスハイライト
- チェックボックス状態保存機能
- 数式はMathJaxで描画

## 使い方

Windows上では
```bash
python3 md2html4lec.py --mermaid sample\demo.md
```
それ以外
```bash
python3 md2html4lec.py --mermaid sample/demo.md
```

## 準備

MarkdownパーサーにPandocを使用している。  
`pandoc` というコマンドが通るように Pandoc を事前にインストールしてPATHが通っている必要あり。

Python自体は各OSのインストール方法に従う。  
例えば、Windowsの場合、Python公式ウェブページかMicrosoft Storeからインストールする。

Pythonライブラリーは `requirements.txt` に記載してある。  
適用方法は下記。
```
pip3 install -r requirements.txt
```
もしくは開発時と全く同じバージョンにするには下記。
```
pip3 install -r requirements_fix.txt
```




