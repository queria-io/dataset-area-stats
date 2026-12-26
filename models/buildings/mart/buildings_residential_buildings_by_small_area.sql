{# 町丁目ごとの、住宅の建築年別の棟数。1 行が国勢調査の小地域 1 つ × 用途 1 つ。
   PLATEAU の建物を数えるだけで、建築年が不明の建物を推計で補わない。 #}

{%- set residential = "('住宅', '共同住宅', '店舗等併用住宅', '店舗等併用共同住宅', '作業所併用住宅')" %}

with small_area as (
    -- 1 つの小地域が複数の形に分かれていることがあるので、1 行にまとめる。
    -- 2 桁 (都道府県コードだけ) の行は名前の無い水面など
    select key_code, min(prefecture_code) as prefecture_code,
        min(prefecture_code || city_code) as city_code, min(area_name) as area_name
    from {{ ref('stg_e_stat_small_area') }}
    where length(key_code) in (9, 11)
    group by key_code
),

building as materialized (
    select *
    from {{ ref('stg_plateau_buildings') }}
    where usage in {{ residential }}
),

-- 建築年がごく一部の建物にしか無い市区町村は、新しい建物だけに年があることが多く、
-- 棟数の内訳が実際と大きくずれるので載せない
covered_city as (
    select city_code
    from building
    where usage = '住宅'
    group by city_code
    having count(year_of_construction) >= 0.5 * count(*)
)

select
    key_code,
    prefecture_code,
    city_code,
    area_name,
    usage,
    count(*) as building_count,
    count(*) filter (where year_of_construction <= 1970) as built_1970_or_earlier_count,
    count(*) filter (where year_of_construction between 1971 and 1980) as built_1971_1980_count,
    count(*) filter (where year_of_construction between 1981 and 1990) as built_1981_1990_count,
    count(*) filter (where year_of_construction between 1991 and 2000) as built_1991_2000_count,
    count(*) filter (where year_of_construction between 2001 and 2010) as built_2001_2010_count,
    count(*) filter (where year_of_construction >= 2011) as built_2011_or_later_count,
    count(*) filter (where year_of_construction is null) as construction_year_unknown_count,
    max(survey_year) as survey_year,
    max(source_year) as source_year
from building
join covered_city using (city_code)
-- 市区町村の境の建物が隣の市区町村の町丁目に入ることがある。隣の町丁目に数棟だけの行ができるので、
-- 市区町村が同じものだけを数える
join small_area using (key_code, city_code)
group by key_code, prefecture_code, city_code, area_name, usage
order by key_code, usage
