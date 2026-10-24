# 必要なときに使う道具

基本の道具（`tools.md`）で足りないときだけ、ここから選ぶ。入れる前に許可を得る。版は使う環境で確かめる。

| やりたいこと | 候補 | 入れ方 | ひとこと |
|---|---|---|---|
| 画像の一括変換・リサイズ・切り抜き | ImageMagick／Pillow | Homebrew・Winget／pip | Pillowで足りればPillowでよい |
| フロー図・依存関係図を自動で配置する | Graphviz（`dot`） | Homebrew・Winget | 日本語フォントを指定する |
| SVGを画像にする | CairoSVG／Inkscape | pip／Homebrew・Winget | CairoSVGは本体のCairoが別に要る |
| 数字の推移を動くグラフにする | Matplotlib（animation） | pip | 報告の動画で使う場面がある |
| クリップを並べ替え、重ね合わせる | MoviePy（2系） | pip | ffmpegで足りればffmpegでよい |
| Canvasで図解を描く | skia-canvas | npm | ブラウザーを使わずに描ける |
| HTMLで組んだ画面を動画にする | HTML／CSS＋Playwright（入っているChromeかChromium） | npm | スライドを並べたような見た目になりやすい。使うときも、要素の動きで意味を伝える。書き出しはアニメーションの時刻をコマごとに進めて撮る |
| PDFを素材として画像にする | Poppler（`pdftoppm`）／PyMuPDF | Homebrew・Winget／pip | — |
| PPTXを画像にする | LibreOffice（`soffice`） | Homebrew・Winget | 導入が大きい |
| 数式を入れる | MathJax | npm | — |

## 環境で違いが出やすい点

- FFmpegは、システムに入れたものとPythonの同梱版が別のことがある。どちらを使ったかを記録する。
- Playwrightのパッケージとブラウザーは別。入っているChromeかChromiumを使い、どちらも無ければ許可を得てPlaywrightのブラウザーを入れる。
- OpenCVのように、同じ環境に1種類だけ入れる決まりのパッケージがある。一覧をまとめて入れない。
- MoviePyは2系のAPIで書く。古いサンプルと混ぜない。
