# 地域ごとの指標

町丁目・メッシュ・市区町村などの地域ごとの指標を、SQL で集計できるテーブルにしたデータセットです。ほかの Queria のデータセットを読んで、地域コードごとの値にしたものを収録しています。

- 地点や建物の値を地域にまとめたもの（地価公示の地点や、住宅の建築年を町丁目ごとに、など）
- いくつかのデータセットを合わせたもの
- いくつかのデータセットから推計したもの（250m メッシュごとの商業地の地価など）

元のデータセットがすでに地域コードで持っている値（国勢調査の小地域の人口など）は収録しません。元のデータセットを読んでください。名前や地区を地域コードに当てる対応表は japan_address_code（住所コード対応表）にあります。スキーマはテーマ（地価なら `land_price`）、テーブルは `<何の値>_by_<地域の単位>`（町丁目の地価なら `price_by_small_area_annual`）です。

## 出典と利用条件

Queria の公開データセット reinfolib・e_stat・japan_address_code・nlftp・poi・plateau を読んで作ります。

| 原典 | 使うテーブル |
| --- | --- |
| [不動産情報ライブラリ](https://www.reinfolib.mlit.go.jp/)（国土交通省） | `reinfolib.real_estate.land_prices`、`reinfolib.real_estate.trade_prices`、`reinfolib.urban_planning.use_districts` |
| [国勢調査 町丁・字等別境界データ](https://www.e-stat.go.jp/gis)（総務省統計局、令和2年） | `e_stat.boundary.small_area_boundaries` |
| [国勢調査 地域メッシュ統計](https://www.e-stat.go.jp/gis)（総務省統計局、令和2年） | `e_stat.census.population_by_mesh_250m` |
| [国土数値情報 鉄道・駅別乗降客数](https://nlftp.mlit.go.jp/ksj/)（国土交通省） | `nlftp.railway.stations`、`nlftp.railway.passengers_by_station_annual` |
| 店舗・施設（Queria の [poi](https://queria.io/datasets/queria/poi)。自治体の営業許可の台帳・公的な施設一覧・AllThePlaces・Overture Maps Foundation Places） | `poi.places.places` |
| [アドレス・ベース・レジストリ](https://dataset.address-br.digital.go.jp/)（デジタル庁） | `japan_address_code.real_estate.trade_district_small_areas` |
| [3D都市モデル（Project PLATEAU）](https://www.geospatial.jp/ckan/dataset/plateau)（国土交通省、各地方公共団体） | `plateau.buildings.buildings` |

- 元データの利用規約に従います
- 不動産情報ライブラリ: 「このサービスは、国土交通省の不動産情報ライブラリのAPI機能を使用していますが、提供情報の最新性、正確性、完全性等が保証されたものではありません。」

## テーブル

| テーブル | 内容 |
| --- | --- |
| `land_price.price_by_small_area_annual` | 町丁目ごとの地価の目安。1 行が国勢調査の小地域 1 つの 1 年 |
| `land_price.commercial_price_estimates_by_mesh_250m` | 250m メッシュごとの商業地の地価の推計値。1 行がメッシュ 1 つ |
| `land_price.residential_trade_price_estimates_by_town` | 町ごとの住宅地の更地の取引単価の推計値。1 行が町 1 つ |
| `buildings.residential_buildings_by_small_area` | 町丁目ごとの、住宅の建築年別の棟数。1 行が国勢調査の小地域 1 つの用途 1 つ |

## 使い方

2025 年の新宿区の町丁目ごとの住宅地の地価:

```sql
SELECT key_code, area_name, residential_price_median_yen_per_m2, residential_point_count
FROM area_stats.land_price.price_by_small_area_annual
WHERE city_code = '13104' AND year = 2025
ORDER BY key_code;
```

新宿区の、商業地の地価の推計値が高いメッシュ:

```sql
SELECT mesh_code, estimated_price_yen_per_m2, estimated_price_low_yen_per_m2, estimated_price_high_yen_per_m2
FROM area_stats.land_price.commercial_price_estimates_by_mesh_250m
WHERE city_code = '13104'
ORDER BY estimated_price_yen_per_m2 DESC
LIMIT 10;
```

世田谷区の町ごとの、住宅地の取引単価の推計値:

```sql
SELECT town_code, district_name, estimated_price_yen_per_m2, estimated_price_low_yen_per_m2, estimated_price_high_yen_per_m2, recent_trade_count
FROM area_stats.land_price.residential_trade_price_estimates_by_town
WHERE city_code = '13112'
ORDER BY town_code;
```

札幌市中央区の、1980 年以前に建った住宅の割合が高い町丁目（建築年が分かる住宅が 50 棟以上）:

```sql
SELECT area_name,
       building_count - construction_year_unknown_count AS known_count,
       round(100.0 * (built_1970_or_earlier_count + built_1971_1980_count) / known_count, 1) AS pct_1980_or_earlier
FROM area_stats.buildings.residential_buildings_by_small_area
WHERE city_code = '01101' AND usage = '住宅' AND known_count >= 50
ORDER BY pct_1980_or_earlier DESC
LIMIT 10;
```

## 町丁目別の地価（land_price.price_by_small_area_annual）の作り方

- 地価公示・地価調査の地点の価格（`reinfolib.real_estate.land_prices`）と、土地だけの取引（宅地(土地)）の㎡単価（`reinfolib.real_estate.trade_prices`）を、町（`key_code` の先頭 9 桁。丁目をまとめた単位）ごとにまとめます。同じ町の丁目には同じ値が入ります
- 地点は位置で町に入れます。取引は位置を地区（大字・町）までしか持たないため、japan_address_code の `real_estate.trade_district_small_areas` で地区を小地域に当て、地区の町すべてに同じ取引を入れます。そのため `trade_count` を町をまたいで合計すると、取引の数より多くなります
- 地区名が住所の台帳にない取引と、同じ名前の大字・町が市区町村に複数ある取引は入りません
- 取引の値はその年までの 3 年分をまとめます。取引の収録は 2005 年第 3 四半期からで、2005・2006 年と最新の年は 3 年に満たない値です
- 件数が少ない町の値は目安になりません。`land_point_count` と `trade_count` と一緒に見てください。地点も取引もない町丁目の行はありません

## 商業地の地価の推計（land_price.commercial_price_estimates_by_mesh_250m）の作り方

Queria が推計した値です。公表値や鑑定評価ではありません。

- 地価公示・都道府県地価調査の、それぞれ一番新しい年の全部の用途の地点で、価格を当てるモデル（LightGBM）を学習します。手がかりは、近くの地点の価格、用途地域と容積率、まわりの人口と店舗・施設の数、駅までの距離と乗降客数です。取引価格は使いません
- 商業地域・近隣商業地域が 5% 以上を占めるメッシュと、商業地の地点があるメッシュについて、メッシュの中心で見積もります
- 低め・高めの値は、地点を 5 組に分けて 1 組ずつ隠して当て、実際の価格の約 8 割が入る幅を、一番近い商業地の地点までの距離ごとに決めたものです
- 計算は `estimates/commercial_price.py` にあります。ビルドのたびに、隠した地点での精度をログに出します

### 精度

地価公示の商業地 6,509 地点（2026 年）を隠して当てた誤差の中央値は 14.0% です。最寄りの商業地の地点の価格をそのまま使うと 27.4% です。

| 一番近い商業地の地点まで | 地点 | 誤差の中央値 |
| --- | --- | --- |
| 250m 未満 | 1,504 | 20.0% |
| 250〜500m | 1,724 | 14.3% |
| 500m〜1km | 1,551 | 11.6% |
| 1〜2km | 1,042 | 11.3% |
| 2km 以上 | 688 | 13.5% |

| 地点の価格（1㎡） | 地点 | 誤差の中央値 | 最寄りの地点の価格での誤差 | 推計値 ÷ 実際の価格の中央値 | 低め・高めの幅に入る割合 |
| --- | --- | --- | --- | --- | --- |
| 10 万円未満 | 2,754 | 12.2% | 20.4% | 1.02 | 82.1% |
| 10 万〜30 万円 | 1,602 | 12.9% | 26.9% | 1.00 | 82.1% |
| 30 万〜100 万円 | 1,210 | 15.4% | 34.6% | 1.02 | 79.7% |
| 100 万〜300 万円 | 607 | 20.4% | 42.3% | 0.99 | 73.1% |
| 300 万円以上 | 336 | 25.7% | 51.8% | 0.87 | 61.0% |

- 価格が高い都心ほど誤差が大きくなります。1㎡ 300 万円以上の地点では誤差の中央値が 25.7% で、推計値は実際の価格より 13% ほど低く出ます。低め・高めの幅に入る地点も 61% に減ります
- 地点どうしが近いのは価格の差が大きい都心や駅前なので、近いほど誤差が大きくなります
- 推計に使っていない実際の取引（商業地の更地、2025 年 1 月〜2026 年 6 月、3 件以上ある 196 地区）の地区ごとの中央値と比べると、誤差の中央値は 23.7% です。最寄りの地点の価格では 27.4% で、この差は地区の選び方で入れ替わることがある大きさです
- 取引 1 件ごとでは誤差の中央値は 29.1% で、低め・高めの幅に入る取引は 54% です。取引の価格は土地の広さ・形・前の道路の幅で大きく変わります

## 住宅の建築年別の棟数（buildings.residential_buildings_by_small_area）の作り方

- PLATEAU の建物（`plateau.buildings.buildings`）のうち、用途が住宅・共同住宅・店舗等併用住宅・店舗等併用共同住宅・作業所併用住宅のものを、建物の代表点が入る小地域ごとに数えます。推計はしていません
- 収録しているのは、用途が「住宅」の建物の半分以上に建築年がある市区町村だけです。それより少ない市区町村では、新しい建物だけに建築年が入っていることがあり、内訳が実際と大きくずれます
- 建築年は原典の値のままです。同じ年の棟数が不自然に多い市区町村もあるため、区分の境に近い年の建物は前後の区分に入っている可能性があります
- 用途が「不明」の建物は数えません。原典の用途に不明が多い市区町村では、実際の住宅の数より少なくなります
- 小地域の境界に入らない建物と、市区町村の境で隣の市区町村の小地域に入る建物は数えません。全体で約 1%、富士市では約 1 割です
- 調査より後に建った建物は含みません。`survey_year` と `source_year` で時点を確認してください

## 住宅地の取引価格の推計（land_price.residential_trade_price_estimates_by_town）の作り方

Queria が推計した値です。公表値や鑑定評価ではありません。

- 当てるのは、住宅地の更地（宅地(土地)）の取引の 1㎡ あたりの単価です。隣地の購入や関係者間の取引など、事情が書かれた取引は使いません
- 取引価格は場所を大字・町までしか公表していないので、大字・町ごとに推計します。大字・町の場所は、その中で人口の一番多い 250m メッシュの中心とみなします。同じ名前の大字・町が市区町村に複数あるものは入りません
- 前の 8 四半期の取引から次の 8 四半期の取引の単価を当てるモデル（LightGBM）を学習し、直近の 8 四半期の取引から今の値を見積もります。手がかりは、その大字・町とまわりの大字・町の取引の中央値と件数、近くの地価公示・都道府県地価調査の地点の価格、用途地域と容積率、まわりの人口と店舗・施設の数、駅までの距離と乗降客数です。土地の広さや前の道路の幅は使いません
- 直近 6 年に取引が 1 件以上ある大字・町を収録し、大字・町に入る町（小地域コードの先頭 9 桁）すべてに同じ値を入れます
- 低め・高めの値は、直近の 8 四半期を見ずに推計したときに、大字・町の取引の中央値の約 8 割が入った幅です。前の 8 四半期の取引の数（0 件、1〜4 件、5 件以上）ごとに決めます
- 計算は `estimates/residential_trade_price.py` にあります。ビルドのたびに、直近の 8 四半期を見ずに推計したときの精度をログに出します

### 精度

2024 年第 2 四半期までの取引で学習し、2024 年第 3 四半期〜2026 年第 2 四半期に取引が 5 件以上あった 6,584 の大字・町の取引の中央値と比べた、誤差の中央値です。

| 前の 2 年のその大字・町の取引 | 大字・町 | 推計 | 一番近い住宅地の地点の価格 | 前の 2 年の取引の中央値 |
| --- | --- | --- | --- | --- |
| 全体 | 6,584 | 17.1% | 20.7% | 17.9% |
| 5 件以上 | 4,245 | 15.6% | 19.5% | 15.9% |
| 1〜4 件 | 2,105 | 19.6% | 22.4% | 22.5% |
| 0 件 | 234 | 24.9% | 26.7% | 26.7% |

- 前の 2 年の取引が無い大字・町の「前の 2 年の取引の中央値」は、一番近い住宅地の地点の価格で代えています
- 前の取引が 5 件以上ある大字・町では、推計はその中央値とほぼ同じ当たり方です。推計が効くのは、取引が少ない大字・町です
- 確かめたのは、取引が 2 年に 5 件以上ある大字・町だけです。取引が少ない大字・町の誤差は、これより大きいと考えてください
- 1 件ごとの取引価格は、土地の広さ・形・前の道路の幅で大きく変わります。推計値は 1 件の土地の値段にはなりません

## ライセンス

このリポジトリのコードのライセンスは [FSL-1.1-MIT](LICENSE.md) です。自分や自社のために使う・動かす・直すのは自由で、同じものを他社向けのサービスとして提供することを禁じます。各バージョンは公開から 2 年たつと MIT License になります。データには適用されません。データの利用条件は、出典の説明を確認してください。

## 上流データの更新

共通ビルドは `datapackage.json` の `dependencies` から公開バージョンを選び、
検証したカタログを `UPSTREAM_CATALOGS` に用意します。
上流を追加するときは接続設定と依存宣言を一緒に更新してください。
外部入力を増やす場合は `scripts/inputs.json` の判定対象も見直してください。
