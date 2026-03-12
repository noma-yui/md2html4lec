#!/usr/bin/env python3

"""
Pandocフィルター
フェンスドコードブロックをPygmentsでハイライトする。
"""

from pandocfilters import toJSONFilter, CodeBlock, RawBlock, Div, RawInline
from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound

import sys
import ast
import html


def inserttagid(instr, tagid):
  tagid = html.escape(tagid)
  outstr = instr.replace("<div", '<div id="{}" '.format(tagid), 1)
  return outstr


def highlight_code(key, value, format, meta):
  if key == 'CodeBlock':
    # value は [attr, code] の形式
    # attr は [id, classes, keyvals]
    # code は コードブロックの文字列
    [[tagid, classes, keyvals], code] = value

    # 言語の特定
    lexer = None
    if classes:
      for cls in classes:
        try:
          if cls == "mermaid":
            # mermaidだけ別扱い
            return None
          else:
            lexer = get_lexer_by_name(cls)
            break # 最初に見つかった言語クラスを使用
        except ClassNotFound:
          print("Pygments lexer not found", file=sys.stderr)
          return None
    else:
      # クラスが無い場合textであつかう
      lexer = get_lexer_by_name("text")
      
    # オプションの解析
    linenosval = False
    hl_lines = []
    linenostart = 1
    linenostep =1
    if "linenos" in classes:
      linenosval = "table"
    for key1, val1 in keyvals:
      if key1 == "linenos":
        linenosval = val1
      elif key1 == "hl_lines":
        try:
          hl_lines = ast.literal_eval(val1)
        except:
          # 何も処理をしない
          pass
      elif key1 == "linenostart":
        linenostart = val1
      elif key1 == "linenostep":
        linenostep = val1

    # PygmentsのHTMLフォーマッタ
    formatter = HtmlFormatter(cssclass='highlightpyg',
                              wrapcode = True,
                              linenos=linenosval,
                              hl_lines=hl_lines,
                              linenostart=linenostart,
                              linenostep=linenostep)
    
    # コードをハイライト
    highlighted_code = highlight(code, lexer, formatter)

    # idを追加
    if tagid:
      highlighted_code = inserttagid(highlighted_code, tagid)

    # Pygmentsの出力はHTMLなので、PandocのRawBlockとして返す
    if format == 'html' or format == 'html5':
      return RawBlock('html', highlighted_code)
    
    # 他のフォーマットの場合は、元のCodeBlockをそのまま返す
    return None # 何も返さないと元の要素が保持される

  return None # 他の要素はそのまま通過させる


if __name__ == "__main__":
  toJSONFilter(highlight_code)
