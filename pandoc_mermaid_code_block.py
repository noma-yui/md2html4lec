#!/usr/bin/env python3

"""
Pandocフィルター
フェンス付きコードブロックでmermaidのやつを描画するHTMLを吐く。
"""
from pandocfilters import toJSONFilter, RawBlock


def mermaid_block(key, value, format, meta):
  if key == 'CodeBlock':
    # value は [attr, code] の形式
    # attr は [id, classes, keyvals]
    # code は コードブロックの文字列
    [[tagid, classes, keyvals], code] = value

    # classesの最初にmermaid
    if not classes:
      # class指定なし
      return None
    if classes[0] != "mermaid":
      return None
    else:
      pass

    # オプションの解析
    if "src" in classes:
      # mermaid ソースの表示
      raw_html = '<pre class="mermaidsrc">'
      raw_html += code
      raw_html += '</pre>'
      return RawBlock('html', raw_html)
    else:
      # mermaid.js でdiagramがかけるように変更
      raw_html = '<pre class="mermaid">'
      raw_html += code
      raw_html += '</pre>'
      return RawBlock('html', raw_html)

  return None # 他の要素はそのまま通過させる


if __name__ == "__main__":
  toJSONFilter(mermaid_block)
