# あの広告で見た！（問題とランキングのルール）

ゲーム本体は nasubi-site の `koukoku` フォルダ（https://nasubi-no-oniwa.com/koukoku/）。
このリポジトリは、ルール `database.rules.koukoku.json` を上げると、自動で Firebase（sakasama-drop）の `koukoku` の部分だけに反映するためのもの。ほかのゲームのルールはそのまま残る。

- 鍵：Settings → Secrets and variables → Actions の `SAKASAMA_SERVICE_ACCOUNT`
- 置き場所：`koukoku/p/問題`（みんなが描いた問題。n＝大きさ、g＝色の並び、a＝作った人、c＝挑戦した人数、w＝正解した人数）、`koukoku/o/公式の番号`（公式の50問の挑戦・正解の人数）、`koukoku/r/問題/人`（問題ごとの速さのランキング）
- 描いた問題は、出したあとは書きかえられない。人数は1ずつしか増やせない。ランキングは自分の記録より速いときだけ書きかわる。
