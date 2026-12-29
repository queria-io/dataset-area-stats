---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: land_price.residential_trade_price_estimates_by_town
title:
  ja: 町別の住宅地の取引価格（推計）
  en: Estimated residential land transaction prices by town
description:
  ja: '住宅地の更地が売買されるときの 1㎡ あたりの単価を、町ごとに Queria が推計した値です。公表値や鑑定評価ではありません。1 行は、直近 6 年に住宅地の更地の取引が
    1 件以上ある町（小地域コードの先頭 9 桁）1 つです。


    - 値は、その大字・町でよく売買される土地の単価の目安です。土地の広さ、形、前の道路の幅による違いは入っていません。地価公示の価格（標準的な土地の正常な価格）とは別の値です

    - 直近の 2 年を見ずに推計して、その 2 年に取引が 5 件以上あった 6,584 の大字・町の取引の中央値と比べると、誤差の中央値は 17.1% です。一番近い住宅地の地点の価格をそのまま使うと
    20.7%、その大字・町の前の 2 年の取引の中央値を使うと 17.9% です

    - 前の 2 年の取引が少ない大字・町ほど誤差が大きくなります。5 件以上で 15.6%、1〜4 件で 19.6%、0 件で 24.9% です。recent_trade_count
    も確認してください


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'Unit prices per square meter at which vacant residential land is traded, estimated
    by Queria for each town. These are not published prices or appraisals. Each row
    is one town (the first 9 digits of the small area code) with at least one transaction
    of vacant residential land in the last six years.


    - A value is a guide to the unit price of the lots typically traded in the district.
    It does not reflect lot size, lot shape, or the width of the front road. It differs
    from the prices of the Land Market Value Publication, which are normal prices
    of standard lots

    - When the latest two years were held out, the median error against the median
    transaction price of the 6,584 districts with five or more transactions in those
    two years was 17.1%. Using the price of the nearest residential point as is gave
    20.7%, and using the district''s median transaction price of the previous two
    years gave 17.9%

    - The error grows where the district had few transactions in the previous two
    years: 15.6% with five or more, 19.6% with one to four, and 24.9% with none. Check
    recent_trade_count as well


    Other notes are in the guide for this table.'
primary_key:
- town_code
- year
- quarter
sources:
- reinfolib
- gis
- e-stat
- ksj
- poi
columns:
- name: town_code
  title:
    ja: 町コード
    en: Town code
  description:
    ja: 小地域コード（key_code）の先頭 9 桁。land_price.price_by_small_area_annual の town_code
      と結合できます
    en: First 9 digits of the small area code (key_code). Joins with town_code in
      land_price.price_by_small_area_annual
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
    ja: 取引価格の市区町村コード。政令指定都市は区
    en: Municipality code of the transaction prices. Wards for designated cities
  entity: jp.city
- name: district_name
  title:
    ja: 大字・町の名前
    en: District name
  description:
    ja: 取引価格の地区名。推計はこの単位で行っています
    en: District name of the transaction prices. The estimates are made in this unit
- name: year
  title:
    ja: 年
    en: Year
  description:
    ja: 推計に使った取引の、一番新しい四半期の年
    en: Year of the latest quarter of the transactions used for the estimate
- name: quarter
  title:
    ja: 四半期
    en: Quarter
  description:
    ja: 推計に使った取引の、一番新しい四半期（1〜4）
    en: Latest quarter (1 to 4) of the transactions used for the estimate
- name: estimated_price_yen_per_m2
  title:
    ja: 取引単価の推計値
    en: Estimated transaction unit price
  description:
    ja: 円/㎡。上から 3 桁に丸めています
    en: Yen per square meter, rounded to three significant digits
- name: estimated_price_low_yen_per_m2
  title:
    ja: 低めの取引単価の推計値
    en: Low estimate of the transaction unit price
  description:
    ja: 円/㎡。確かめた大字・町の約 1 割で、取引の中央値がこれより低い値でした
    en: Yen per square meter. In about 10% of the districts checked, the median transaction
      price was lower than this
- name: estimated_price_high_yen_per_m2
  title:
    ja: 高めの取引単価の推計値
    en: High estimate of the transaction unit price
  description:
    ja: 円/㎡。確かめた大字・町の約 1 割で、取引の中央値がこれより高い値でした
    en: Yen per square meter. In about 10% of the districts checked, the median transaction
      price was higher than this
- name: recent_trade_count
  title:
    ja: 直近 2 年の取引の数
    en: Transactions in the last two years
  description:
    ja: その大字・町の、一番新しい四半期までの 8 四半期の住宅地の更地の取引の数
    en: Number of transactions of vacant residential land in the district in the eight
      quarters up to the latest quarter
- name: nearest_residential_point_distance_m
  title:
    ja: 一番近い住宅地の地点までの距離
    en: Distance to the nearest residential point
  description:
    ja: m。大字・町の代表点から、地価公示・都道府県地価調査の住宅地の地点までの直線距離
    en: Meters. Straight-line distance from the representative point of the district
      to the nearest residential point of the Land Market Value Publication or the
      Prefectural Land Price Survey
- name: latitude
  title:
    ja: 緯度
    en: Latitude
  description:
    ja: 大字・町の代表点。大字・町の中で人口の一番多い 250m メッシュの中心
    en: Representative point of the district, the center of the most populous 250
      m mesh in the district
- name: longitude
  title:
    ja: 経度
    en: Longitude
  description:
    ja: 大字・町の代表点
    en: Representative point of the district
---
# 町別の住宅地の取引価格（推計）

住宅地の更地が売買されるときの 1㎡ あたりの単価を、町ごとに Queria が推計した値です。公表値や鑑定評価ではありません。1 行は、直近 6 年に住宅地の更地の取引が 1 件以上ある町（小地域コードの先頭 9 桁）1 つです。

- 不動産情報ライブラリの取引価格は、場所を大字・町までしか公表していません。推計は大字・町ごとに行い、同じ大字・町に入る町には同じ値が入ります
- 前の 2 年のまわりの大字・町とその大字・町の取引の中央値、近くの地価公示・都道府県地価調査の地点の価格、用途地域と容積率、人口、店舗の数、駅の乗降客数から推計しています
- 値は、その大字・町でよく売買される土地の単価の目安です。土地の広さ、形、前の道路の幅による違いは入っていません。地価公示の価格（標準的な土地の正常な価格）とは別の値です
- 直近の 2 年を見ずに推計して、その 2 年に取引が 5 件以上あった 6,584 の大字・町の取引の中央値と比べると、誤差の中央値は 17.1% です。一番近い住宅地の地点の価格をそのまま使うと 20.7%、その大字・町の前の 2 年の取引の中央値を使うと 17.9% です
- 前の 2 年の取引が少ない大字・町ほど誤差が大きくなります。5 件以上で 15.6%、1〜4 件で 19.6%、0 件で 24.9% です。recent_trade_count も確認してください
- 低め・高めの値は、大字・町の取引の中央値の約 8 割が入る幅です。1 件ごとの取引価格はこれより大きく散らばります
- 毎月作り直し、一番新しい四半期の値だけを収録しています
