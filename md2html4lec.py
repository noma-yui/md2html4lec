import subprocess
import pathlib
import io
import argparse
import frontmatter # python-frontmatter
import bs4
import html5lib
import re
import logging as logg
logger = logg.getLogger(__name__)
loghandler = logg.StreamHandler()


# pathの通ったpandoc実行ファイル
pandoc_cmd = "pandoc"
# pandoc中のcode blockをpygmentsに渡すフィルター
filterscript = "pandoc_pygments_highlight_code.py"
# pandoc中のcode blockをmermaidで書けるようにするフィルター
filterscript2 = "pandoc_mermaid_code_block.py"


########################
if __name__ != "__main__":
  logger.error("Please call this file from console.")
  exit()

########################
# parse arguments
parser = argparse.ArgumentParser(description='convert')

# input
parser.add_argument('input_file', metavar='FILENAME', type=str,
                help='filename.')
parser.add_argument('--debug',
                    required = False,
                    action = "store_true",
                    dest = "debug",
                    help='DEBUG')
parser.add_argument('--mermaid',
                    required = False,
                    action = "store_true",
                    dest = "mermaid",
                    help='flag to draw diagram with mermaid.js')

args = parser.parse_args()

########################
# parse arguments
# copy
input_file = args.input_file
flag_debug = args.debug
flag_mermaid = args.mermaid

# check input file suffix
if pathlib.Path(input_file).suffix != ".md":
  logger.error("Input file must be a markdown file.")
  exit()


if flag_debug:
  logger.setLevel(logg.DEBUG)
  loghandler.setLevel(logg.DEBUG)
else:
  logger.setLevel(logg.INFO)
  loghandler.setLevel(logg.INFO)

formatter = logg.Formatter('%(levelname)s : %(name)s : %(message)s')
loghandler.setFormatter(formatter)
logger.addHandler(loghandler)


#####################
# set output_file name
output_file =  pathlib.Path(input_file).with_suffix(".html")
input_file_dir = pathlib.Path(input_file).resolve().parent

#####################
thisfilepath = pathlib.Path(__file__)
scriptpardir = thisfilepath.parent

#####################
cssfiles = ["in_css.css", "in_pygments.css"]

cssfiles2 = []
for item in cssfiles:
  tmppath = scriptpardir / pathlib.Path(item)
  cssfiles2.append(str(tmppath))
cssfiles = cssfiles2

#####################
footer_scripts = []

#####################
# Jeykill-style YAML front matter

with open(input_file, "r", encoding="utf-8") as f:
  obj = frontmatter.load(f)
  yaml_dic = obj.metadata # YAML (front matter)
  markdown_text = obj.content # Markdown


with open(input_file, "r", encoding="utf-8") as f:
  input_file_str = f.read()

# Front Matters
if "title" in yaml_dic.keys():
  page_title = yaml_dic["title"]
else:
  page_title = "ページタイトル"


#####################
## DEBUG
logger.debug("yaml_metadata={}".format(yaml_dic))

#####################
## yaml データでLiquid表記Objectを置換
# https://shopify.github.io/liquid/basics/introduction/

def get_nested_value(d, keys):
  """
  ネストされた辞書から値を取得するヘルパー関数
  """
  current_data = d
  for key in keys:
    if isinstance(current_data, dict) and key in current_data:
      current_data = current_data[key]
    else:
      return None  # キーが見つからない、またはパスが不正
  return current_data

def replace_placeholder_nested(match):
  """
  マッチした文字列を置換する関数
  """
  full_path = match.group(1)  # 例: "mydata2.mydata21"
  # パスをキーのリストに分割
  keys = full_path.split('.') 
  # キーの前後の空白を削除
  keys = [item.strip() for item in keys]

  value = get_nested_value(yaml_dic, keys)

  if value is not None:
    return str(value)  # 見つかった値を文字列として返す
  else:
    return match.group(0) # 値が見つからない場合は元のプレースホルダーを返す


# replace
replaced_markdown = ""
with io.StringIO() as frep:
  for linestr in markdown_text.splitlines():
    replaced_linestr = re.sub(r"\{\{([^}]+)\}\}", replace_placeholder_nested, linestr)
    frep.write(replaced_linestr + "\n")
  
  frep.seek(0)
  replaced_markdown = frep.getvalue()

# trim white spaces $ x+y $ -> $x+y$
def trim_inline_math_spaces(md_text):
    # コードブロック(```...```)とインラインコード(`...`)をスキップしつつ、
    # エスケープされていない単一の $ ... $ にマッチさせる正規表現
    pattern = re.compile(
        r"(?P<code>```[\s\(\S\)]*?```|`[^`\n]+`)"  # コードブロック・インラインコード
        r"|(?<!\\)(?<!\$)\$(?!\$)[ \t]*([^\n$]+?)[ \t]*(?<!\\)\$(?!\$)"  # インライン数式
    )

    def _replace(match: re.Match) -> str:
        # コードブロック内の場合はそのまま返す
        if match.group("code") is not None:
            return match.group("code")
        # 数式の中身の前後の半角スペース・タブを削除して $...$ にする
        math_content = match.group(2).strip()
        return f"${math_content}$"

    return pattern.sub(_replace, md_text)

replaced_markdown = trim_inline_math_spaces(replaced_markdown)


markdown_text = replaced_markdown


#####################
# Pandoc を使い MarkdownファイルをHTML sunippetに変換する

filterscriptpath = scriptpardir / pathlib.Path(filterscript)
filterscriptpath2 = scriptpardir / pathlib.Path(filterscript2)

inner_html = None
try:
  command = [pandoc_cmd, "--to", "html5",
             # "-f", "markdown+east_asian_line_breaks",
             "-f", "markdown+east_asian_line_breaks+tex_math_single_backslash",# \( \) を数式に
             "--embed-resources",
             "--resource-path", str(input_file_dir),
             "--mathjax",
             "--columns=1000",
             "-F", str(filterscriptpath)
             ]
  logger.debug(str(command))
  if flag_mermaid:
    command.append("-F")
    command.append(str(filterscriptpath2))
    
  comp_obj = subprocess.run(command, \
                            input=markdown_text, \
                            check=True, text=True,\
                            capture_output=True,
                            encoding="utf-8")
  inner_html = comp_obj.stdout
except subprocess.CalledProcessError as e:
  logger.error("Pandocの実行中にエラーが発生しました: {}".format(e))
  logger.error("標準エラー出力: {}".format(e.stderr))
except FileNotFoundError:
  logger.error("エラー: Pandocが見つかりません。Pandocがシステムにインストールされ、PATHが設定されていることを確認してください。")

#####################
# Beautiful SoupでHTMLを整形していく

# HTMLからTable of Contents (TOC)を生成する
def make_toc(in_html):
  # in_html h1要素などに id がついていることを期待している。
  # headings リスト、TOCにするヘッドライン
  soup = bs4.BeautifulSoup(in_html, 'html.parser')
  # 目次を格納するリスト
  toc = []
  # h1, h2, h3など、
  headings = ['h1', 'h2', 'h3'] # TODO 後で引数化する
  # 見出しタグを検索
  headers = soup.find_all(headings)

  for header in headers:
    # 見出しのテキストを取得
    header_text = header.get_text(strip=True)
    # アンカーID
    anchor_id = header.attrs["id"]
    #
    # 見出しのレベルを判断
    if header.name == 'h1':
      toc.append({'level': 1, 'text': header_text, 'id': anchor_id})
    elif header.name == 'h2':
      toc.append({'level': 2, 'text': header_text, 'id': anchor_id})
    elif header.name == 'h3':
      toc.append({'level': 3, 'text': header_text, 'id': anchor_id})

  # 目次HTMLを生成
  toc_html = '<details open class="toc"><summary>目次</summary>\n'
  current_level = 0
  for item in toc:
    if item['level'] > current_level:
      if item['level'] == 1:
        toc_html += "<ul>"
      else:
        toc_html += "<ul><li>" * (item['level'] - current_level-1)
        toc_html += "<ul>"
    elif item['level'] < current_level:
      toc_html += "</li>"
      toc_html += "</ul></li>" * (current_level - item['level'])
    else:
      toc_html += "</li>"
    toc_html += f'<li><a href="#{item["id"]}">{item["text"]}</a>'
    
    current_level = item['level']
  
  if current_level != 1:
    toc_html += "</ul></li>" * (current_level-1) # 閉じタグの調整
    toc_html += "</ul>"
  else:
    toc_html += "</ul>" # 閉じタグの調整
  toc_html += "</details>"
  return toc_html



def assign_id_tasklist(soup):
  #######################
  # 次のようなHTMLのcheckboxにidをつける
  # <ul class="task-list">
  #   <li><input type="checkbox">task1</li>
  #   <li><input checked type="checkbox">task2 done</li>
  # </ul>
  #######################
  tasklists = soup.css.select(".task-list")

  checkboxidnum = 0

  for tlist in tasklists:
    checkboxes = tlist.find_all("input", type="checkbox")
    for cbox in checkboxes:
      cbox["id"] = "task_list_check" + str(checkboxidnum)
      checkboxidnum +=1

def assign_id_detail(soup):
  #######################
  # 次のようなHTMLのdetailにidをつける
  # 問題１です。
  # <details class="kaitourei save_my_state">
  # <summary>
  # 回答例
  # </summary>
  # これが回答１です
  # </details>
  # <p>リスト内のDetailタグ</p>
  # <ul>
  # <li>リストです。回答です。
  # <details class="kaitourei save_my_state">
  # <summary>
  # 回答例
  # </summary>
  # </li></ul>
  #######################
  detailslists = soup.css.select("details.save_my_state")

  detailsidnum = 0

  for deta in detailslists:
    deta["id"] = "details_save" + str(detailsidnum)
    detailsidnum +=1



# 動的に生成されたHTMLを保存するスクリプト
saveHTMLButtonScript="""
    function saveHTML() {{
      // DOMParserを使ってDOMに変換
      const parser = new DOMParser();
      const dom2 = parser.parseFromString(initialHtmlSource, "text/html");
      // task-list checkbox checked state
      orig_checkboxes = dom2.querySelectorAll("ul.task-list input[type='checkbox']")
      orig_checkboxes.forEach((item) => {{
        // 今の tags を取得
        currentele = document.getElementById(item.id);
        if (currentele.checked) {{
          item.setAttribute("checked", "true");
        }} else {{
          item.removeAttribute("checked");
        }}
      }})

      // details open state
      orig_details = dom2.querySelectorAll("details.save_my_state");
      orig_details.forEach((item) => {{
        // idで現状の状態を見る。
        currentele = document.getElementById(item.id);
        
        if (currentele.open) {{
          item.setAttribute("open", "true");
        }} else {{
          item.removeAttribute("open");
        }}
      }})

      // HTMLをBlobとして作成
      // XMLSerializerを使ってHTML文字列に変換
      updatedHtmlString = dom2.documentElement.outerHTML;
      const blob = new Blob([updatedHtmlString], {{ type: 'text/html' }});
      const url = URL.createObjectURL(blob);

      // ダウンロードリンクを生成
      const a = document.createElement('a');
      a.href = url;
      a.download = '{title}.html'; // ダウンロード時のファイル名
      document.body.appendChild(a); // リンクを一時的にDOMに追加
      a.click(); // クリックイベントを発火させてダウンロードを開始
      document.body.removeChild(a); // リンクをDOMから削除
      URL.revokeObjectURL(url); // URLを解放
    }}

    // ボタンにこの関数を紐付ける
    document.getElementById('saveButton').addEventListener('click', saveHTML);
    document.getElementById('saveButton2').addEventListener('click', saveHTML);
    // initial html source を取得する
    const initialHtmlSource = document.documentElement.outerHTML;
""".format(title = page_title)
footer_scripts.append(saveHTMLButtonScript)

mathjax_config = """<script>
  window.MathJax = {
  tex: {
    tags: 'ams'
  }
};
</script>
"""
headstr ="""<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="utf-8" >
    <title>{title}</title>
    {mathjax_config}
    <script id="MathJax-script" defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
  </head>
  <body>
""".format(title = page_title, mathjax_config=mathjax_config)


if flag_mermaid:
  footstr ="""<script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    mermaid.initialize({ startOnLoad: true });
  </script>"""
else:
  footstr =""

footstr +="""
    </body>
  </html>
  """


with io.StringIO() as f, \
  open(str(output_file), 'w', encoding='utf-8') as f2:
  f.write(headstr)
  f.write(inner_html)
  f.write(footstr)
  f.seek(0) # 先頭に戻す
  # html5
  soup = bs4.BeautifulSoup(f, "html5lib")
  # CSS埋め込み
  for cssfilename in cssfiles:
    with open(cssfilename, "r", encoding='utf-8') as fcss:
      # styleタグを作成
      style_tag = soup.new_tag('style')
      css_content = fcss.read()
      # CSSルールを追加
      style_tag.string = css_content
      # headタグにstyleタグを追加
      soup.head.append(style_tag)
  
  # TOC 埋め込み
  toc_html = make_toc(inner_html)
  new_toc_soup = bs4.BeautifulSoup(toc_html, 'html.parser')
  # body_tag.insert(0, new_toc_soup)
  soup.body.insert(0, new_toc_soup)
  
  #######################
  # タスクリストのチェックボックスにidを振る
  # <ul class="task-list">
  #   <li><input type="checkbox">task1</li>
  #   <li><input checked type="checkbox">task2 done</li>
  # </ul>
  assign_id_tasklist(soup)
  #######################
  # details タグでsavemeクラスのものにidを振る
  assign_id_detail(soup)


  # body先頭にHTML保存ボタンを設置
  button = soup.new_tag("button", id="saveButton", type="button")
  button.string = "HTMLを保存"
  soup.body.insert(0, button)
  
  # body末尾にHTML保存ボタンを設置
  button2 = soup.new_tag("button", id="saveButton2", type="button")
  button2.string = "HTMLを保存"
  soup.body.append(button2)

  # body末尾にJavaScript埋め込み
  for footscript in footer_scripts:
    script_tag = soup.new_tag("script")
    script_tag.string = footscript
    soup.body.append(script_tag)
  
  # HTMLのコメント＜！－－　ーー＞を消す
  comments = soup.find_all(string=lambda text: isinstance(text, bs4.Comment))
  for comment in comments:
    logger.info("deleted html comment={}".format(comment))
    comment.extract()

  # 保存する
  f2.write(soup.encode(formatter="html5").decode('utf-8'))



