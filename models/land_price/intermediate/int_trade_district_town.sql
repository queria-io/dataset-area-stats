{# 町 (key_code の先頭 9 桁) ごとの、取引の地区 (大字・町)。1 つの町に地区が複数あるときは、市区町村コードと名前の順で最初の地区 #}

select
    town_code,
    arg_min(city_code, (city_code, district_name)) as city_code,
    arg_min(district_name, (city_code, district_name)) as district_name
from {{ ref('stg_japan_address_code_trade_district_small_area') }}
where town_code is not null and larger_section_town_count = 1
group by town_code
order by town_code
