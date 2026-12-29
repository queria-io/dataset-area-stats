---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: land_price.commercial_price_estimates_by_mesh_250m
title:
  ja: 250m メッシュ別の商業地の地価（推計）
  en: Estimated commercial land prices by 250 m mesh
description:
  ja: '商業地の 1㎡ あたりの価格を、250m メッシュごとに Queria が推計した値です。公表値や鑑定評価ではありません。1 行は、商業地域・近隣商業地域がかかるメッシュか、地価公示・都道府県地価調査の商業地の地点があるメッシュ
    1 つです。


    - 値は、メッシュの中心のあたりにある標準的な商業地の価格の目安です。土地の広さ、形、前の道路の幅による違いは入っていません

    - 地価公示の商業地 6,509 地点を隠して当てたときの誤差の中央値は 14.0% です。最寄りの商業地の地点の価格をそのまま使うと 27.4% です（2026
    年の地点で測った値）

    - 価格が高い都心ほど誤差が大きくなります。1㎡ 300 万円以上の 336 地点では誤差の中央値が 25.7% で、推計値は実際の価格より 13% ほど低く出ます。低め・高めの幅に入る地点も
    61% です


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'Commercial land prices per square meter, estimated by Queria for each 250 m
    mesh. These are not published prices or appraisals. Each row is one mesh that
    overlaps a commercial or neighborhood commercial zone, or that contains a commercial
    point of the Land Market Value Publication or the Prefectural Land Price Survey.


    - A value is a guide to the price of a standard commercial lot around the center
    of the mesh. It does not reflect lot size, lot shape, or the width of the front
    road

    - When 6,509 commercial points of the Land Market Value Publication were hidden
    and estimated, the median error was 14.0%. Using the price of the nearest commercial
    point as is gave 27.4% (measured on the 2026 points)

    - The error grows where prices are high, in city centers. At the 336 points priced
    at 3 million yen per square meter or more, the median error was 25.7%, the estimates
    were about 13% lower than the actual prices, and 61% of the points fell within
    the low and high values


    Other notes are in the guide for this table.'
primary_key:
- mesh_code
- year
sources:
- reinfolib
- gis
- e-stat
- ksj
- poi
columns:
- name: mesh_code
  title:
    ja: 250m メッシュコード
    en: 250m mesh code
  description:
    ja: 4 分の 1 地域メッシュのコード（10 桁）。e_stat.boundary.mesh_250m_boundaries と結合できます
    en: Code of the quarter regional mesh (10 digits). Can be joined with e_stat.boundary.mesh_250m_boundaries
  entity: jp.mesh
- name: prefecture_code
  title:
    ja: 都道府県コード
    en: Prefecture code
  entity: jp.prefecture
- name: city_code
  title:
    ja: 市区町村コード
    en: Municipality code
  description:
    ja: メッシュの中心を含む市区町村。政令指定都市は区。中心が海や川のときは一番近い町丁目の市区町村で、どの町丁目とも重ならないメッシュは NULL
    en: Municipality containing the center of the mesh. Ward for designated cities.
      When the center is in the sea or a river, the municipality of the nearest town
      and block area; NULL for meshes that overlap no town and block area
  entity: jp.city
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: 推計に使った地価公示・都道府県地価調査の地点の、一番新しい年
    en: Latest year of the Land Market Value Publication and Prefectural Land Price
      Survey points used for the estimate
- name: estimated_price_yen_per_m2
  title:
    ja: 価格の推計値
    en: Estimated price
  description:
    ja: 円/㎡。上から 3 桁に丸めています
    en: yen/㎡. Rounded to the top 3 digits
- name: estimated_price_low_yen_per_m2
  title:
    ja: 価格の推計値（低め）
    en: Estimated price (low)
  description:
    ja: 円/㎡。隠した地点の約 1 割がこれより低い値でした
    en: yen/㎡. About 10% of the hidden points had values lower than this
- name: estimated_price_high_yen_per_m2
  title:
    ja: 価格の推計値（高め）
    en: Estimated price (high)
  description:
    ja: 円/㎡。隠した地点の約 1 割がこれより高い値でした
    en: yen/㎡. About 10% of the hidden points had values higher than this
- name: nearest_commercial_point_distance_m
  title:
    ja: 一番近い商業地の地点までの距離
    en: Distance to the nearest commercial-area point
  description:
    ja: m。メッシュの中心からの直線距離
    en: m. Straight-line distance from the mesh center
- name: latitude
  title:
    ja: 緯度
    en: Latitude
  description:
    ja: メッシュの中心
    en: Center of the mesh
- name: longitude
  title:
    ja: 経度
    en: Longitude
  description:
    ja: メッシュの中心
    en: Center of the mesh
---
# 250m メッシュ別の商業地の地価（推計）

商業地の 1㎡ あたりの価格を、250m メッシュごとに Queria が推計した値です。公表値や鑑定評価ではありません。1 行は、商業地域・近隣商業地域がかかるメッシュか、地価公示・都道府県地価調査の商業地の地点があるメッシュ 1 つです。

- 近くの地点の価格・用途地域と容積率・人口・店舗の数・駅の乗降客数から推計しています
- 値は、メッシュの中心のあたりにある標準的な商業地の価格の目安です。土地の広さ、形、前の道路の幅による違いは入っていません
- 地価公示の商業地 6,509 地点を隠して当てたときの誤差の中央値は 14.0% です。最寄りの商業地の地点の価格をそのまま使うと 27.4% です（2026 年の地点で測った値）
- 価格が高い都心ほど誤差が大きくなります。1㎡ 300 万円以上の 336 地点では誤差の中央値が 25.7% で、推計値は実際の価格より 13% ほど低く出ます。低め・高めの幅に入る地点も 61% です
- 低め・高めの値は、隠した地点の約 8 割が入る幅です。実際の取引価格はこれより大きく散らばります
- 商業地の地点から離れたメッシュは確かめられる地点が少ないため、nearest_commercial_point_distance_m も確認してください
- 毎月作り直し、一番新しい年の値だけを収録しています
