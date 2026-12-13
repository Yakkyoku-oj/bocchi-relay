# メール保護と GPG 署名

| 目的 | 実施する範囲 |
|---|---|
| 公開状態だけを知りたい | 初期設定の確認だけ。設定・鍵・履歴に書き込まない |
| 今後のメールだけを変更したい | 初期設定まで。保護なしも選択可能 |
| 今後の署名だけを始めたい | 現在のメールを確認し GPG 署名の節へ |
| 過去にも適用したい | 初期設定と必要な署名設定の後、過去の履歴へ。ローカルで止めてもよい |

手順中の山括弧は実測値に置き換える。秘密情報や個人アドレスはチャット、コマンド履歴、追跡ファイル、共有ログに残さない。CLI の例で `<scripts>` は信頼できる git-privacy-signing スキル配下の scripts の絶対パス。Python 3.10 以上と Git を使う。署名には GnuPG が必要。

## 初期設定

1. 対象ルートで `git rev-parse --show-toplevel`、`git status --short --branch` を確認する。不一致・信頼エラーなら停止する。別の作業ツリーを指す環境変数を除き、フックや Git・GPG の設定、実行ファイルの出所を確認する。既存の `git config --local --get user.email` と未設定の別を非公開で控える。
2. GitHub の Settings → Emails で Keep my email addresses private と Block command line pushes that expose my email を確認する。変更はアカウント全体に影響するので本人の承認を得る。後者は直近の作者メールに対する保護であり、本文や過去分は別途検査する。拒否時は送信を止め、保護を自動解除しない。
3. 未選択なら保護を維持する。公開を許可した本人メールもクローンに残る。公開の許可を撤回した場合は今後の値を変更し、過去分を別途検討する。

GitHub では Settings → Emails の非公開設定で表示される本人の noreply を確認する。保護を選ばない場合は対象リポジトリと公開してよい本人の値を確認する。選択変更時も承認された値だけを `git config --local user.email "<選択した値>"` で設定し、同じ環境で `git var GIT_AUTHOR_IDENT` と `git var GIT_COMMITTER_IDENT` を本人が非公開で照合する。

本人が確認した値を非公開の子プロセス環境 `BOCCHI_EXPECTED_EMAIL` に一時的に渡し、終了後に破棄する。値を実効設定から自動採用しない。本人がこのリポジトリで公開を許可したときだけ `--allow-personal` を付ける。既定は GitHub noreply 用。他サービスでは匿名アドレスを手動照合する。

```sh
python -I -B "<scripts>/inspect_identity.py" --repo .
```

`identity_matches` が真でも本人確認の代わりにはならない。false または非ゼロ終了なら commit を止め、環境変数、引数と設定の相違を確認する。commit 後と push 前の本文・ファイル検査は [Git 規則](git-workflow.md#メールアドレスの保護) に従う。

## GPG 署名を選ぶ場合

1. 署名しなければこの節を飛ばす。本人が非公開の端末で `gpg --list-secret-keys --keyid-format long` を確認する。新規なら本人が `gpg --full-generate-key` で署名可能な鍵を作り、コミッターと同じメール、保護用パスフレーズ、期限を指定する。秘密鍵の退避・失効手段を本人が確保する。
2. `gpg --list-keys --with-subkey-fingerprint` で本人が全 UID と署名用鍵を確認する。他の UID も公開され得るため、非公開情報があれば登録を止める。本人が `gpg --armor --export <主鍵の完全な指紋>` の**公開鍵のみ**を Settings → SSH and GPG keys → New GPG key に登録する。本人のアカウントで確認されたメールと一致させる。
3. 承認されたリポジトリで変更前のローカル値と未設定の別を控え、次を実行する。署名用副鍵を固定する場合はその指紋を使う。

```sh
git config --local gpg.format openpgp
git config --local user.signingkey '<署名鍵の完全な指紋>!'
git config --local commit.gpgsign true
```

4. 隔離環境で同じ設定の署名付きコミットを試し、`git verify-commit HEAD` と `git log -1 --format=%GF` を非公開で照合する。実送信後は対象 ID の GitHub の Verified 表示と署名者を別途確認する。失敗したらメール・鍵・期限を点検し、署名を迂回しない。取り消す場合は本人の承認を得て元の値に戻し、未設定だった項目だけを `git config --local --unset <キー>` で解除する。

## 過去の履歴

設定変更だけで過去の記録は消えない。明示依頼を確認し、[履歴修正の条件](git-workflow.md#個人情報を保護するための履歴修正) に従い退避・復元・隔離検証を行う。

メール変更と署名追加は独立して選ぶ。署名は移行時点で付与したもので、当時の署名とは扱わない。メール一致だけでは本人と断定できない。各旧 ID の作者とコミッターの帰属を本人が確認し、対象外の人物の情報を替えず、他人の変更には署名しない。

### 退避と復元試験

1. 対象 URL と単一のブランチ ref、権限・合意、保護設定を確認する。未コミット変更は所有者と分離・保全し、履歴操作はクリーンな環境だけで行う。`git remote get-url --push --all origin` は認証情報を含まない単一 URL であること。URL の書換え・ミラー・別宛先・意図しないフックがあれば停止する。
2. `git ls-remote --refs <URL>` の一覧を非公開で控え、対象の旧先端を `git rev-parse <ref>` と照合する。未送信の成果がある場合は先に通常手順で取り扱う。浅いコピー、部分クローン、置換参照、grafts、所有者不明、署名済みタグや既存署名の追跡を維持できない場合は停止する。
3. 最新の確定済み先端から、本人のみが読めるリポジトリ外の新規領域に保存する。以下は main の例。退避元・復元先・作業用コピーを分け、バックアップは送信しない。

```sh
git bundle create <private>/before.bundle refs/heads/main
git bundle verify <private>/before.bundle
git clone -b main <private>/before.bundle <private>/restore
git -C <private>/restore fsck --full
git -C <private>/restore rev-parse HEAD
git clone -b main <private>/before.bundle <private>/candidate
```

復元先と元の先端、`git rev-list --objects main`、全時点のツリー、回帰結果を比較する。復元できなければ中止する。

### 候補の作成と照合

1. 対象 ID、本人の両欄、変更内容、署名する範囲、影響する参照を提示し、ローカル修正の承認を得る。以降は candidate の中だけで作業する。本人メールの誤用、署名者が不明な履歴、特殊ヘッダー、既存署名を失う変更は自動処理しない。
2. `git rev-list --reverse --topo-order main` の親から順に `git cat-file commit <旧ID>` をバイト単位で読む。新旧対応表を非公開領域に作る。変更のない commit は親も変わらなければそのまま再利用する。
3. 再作成する各 commit では元の author と committer の氏名、メール、日時（秒とタイムゾーン）を子プロセスの GIT_AUTHOR_NAME、GIT_AUTHOR_EMAIL、GIT_AUTHOR_DATE と対応する GIT_COMMITTER_* に渡す。保護対象の本人メールだけを確認済み noreply に替える。元の tree と対応表から得た新しい親を元の順に使い、`git commit-tree <tree> -p <新しい親> -S<署名鍵の指紋>!` に空行以後の元本文を標準入力で渡す。根では -p を省き、複数親は -p を繰り返す。署名しない場合は -S を省く。返された完全な ID を対応表に追加する。作成失敗時は停止し、旧履歴を維持する。
4. 新先端を `git switch --detach <新ID>` で検査する。個人情報を含む旧先端やバックアップ用の参照は送らない。BOCCHI_OLD_EMAIL と BOCCHI_EXPECTED_EMAIL に確認済み旧・新メールを一時的に渡す。署名だけなら同じ値。署名時は BOCCHI_SIGNER に実際の署名鍵（副鍵なら副鍵）の完全な指紋を指定し、必ず --signed を付ける。

```sh
python -I -B "<scripts>/verify_history.py" --repo . --old <旧ID> --new <新ID> --signed
```

`history_matches` が真かつ終了コード 0 の場合のみ進める。作成者・コミッターの両方が指定メールの commit は署名対象として照合される。異なる本人メールが複数ある等、この検査で証明できない場合は停止する。検査は本文やファイルが変わらないことを調べるため、既存の漏えいを別途確認する。新先端から到達する全オブジェクトとパス、本文、署名を調べ、元のメールや未承認の情報が残れば送らない。全体回帰、参照と署名の確認を再実施する。

## リモート置換

ローカル移行だけならここで終了する。通常の取り込み承認で置換しない。専用スキルが使えない場合も停止する。

1. candidate の origin は当初バックアップを指す。送信依頼があり、URL を確認できた場合だけ、隔離コピーで `git remote set-url origin <URL>` を行う。実送信先と全 ref を再確認する。競合例として、退避時の A から先端が B に進んだら、A 由来の候補で B を上書きしない。B から退避・作成・照合をやり直し、再承認を得る。
2. [例外の条件](git-workflow.md#メール保護署名移行時だけのリモート置換) を確認する。利用者が承認した内容を approval に固定し、現在の観測値を別に取得する。例は署名あり。メールのみなら signed は false。live は送信直前に実測した完全な ID。変更した承認値を実測値で補わない。

```json
{"repo":"<candidate>","ref":"refs/heads/main","live":"<実測ID>",
 "approval":{"action":"replace-email-signing-history","signed":true,
 "url":"<URL>","ref":"refs/heads/main","old":"<旧ID>","new":"<新ID>"}}
```

3. 上記 JSON を `python -I -B "<scripts>/check_migration.py"` の標準入力に渡す。履歴照合と同じ環境を使う。本人の承認や通信を代行するツールではない。blocked・異常終了は停止。already_current なら再送せず事後確認へ進む。matched の場合だけ、再照合した値で一度だけ送る。

```sh
git push --no-follow-tags --force-with-lease=refs/heads/main:<旧ID> <URL> <新ID>:refs/heads/main
```

## 復旧と通常運用への復帰

- 拒否・通信断・検証失敗では送信を停止し、同じ URL の全 ref を再取得する。旧先端なら元を維持し、新先端なら再送せず検査する。その他の値や取得不能なら関係者と確認するまで操作しない。保護設定の解除、無条件の強制送信、旧履歴の自動再公開は禁止する。
- ローカルの復旧には検証済み before.bundle を別の新規領域に復元し、元の先端とオブジェクトを照合する。自分の更新から先端が動いた ref を上書きしない。リモート復旧が必要なら影響・個人情報再露出・管理権限と競合を調べ、別途明示承認を求める。この移行の承認やコマンドは再利用しない。
- 新先端と他の ref の不変性、GitHub の署名表示、メールを照合する。旧クローンは作業差分を保全してから新規 clone に切り替える。旧履歴を merge しない。旧 ID 参照を対応表で追跡し、キャッシュや他のクローンからの完全消去は保証しない。
- 新しい作業コピーではローカル設定が引き継がれないので初期設定を再確認する。次の承認済み commit で署名と親を確認し、通常の送信検査と fast-forward push に戻す。

参考資料は [GitHub の鍵作成](https://docs.github.com/en/authentication/managing-commit-signature-verification/generating-a-new-gpg-key)、[署名のメール照合](https://docs.github.com/en/authentication/troubleshooting-commit-signature-verification/using-a-verified-email-address-in-your-gpg-key)、[Git の送信仕様](https://git-scm.com/docs/git-push)、[参考記事](https://zenn.dev/airrnot1106/articles/aed5f156e508db)。
