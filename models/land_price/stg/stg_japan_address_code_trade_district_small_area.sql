{# japan_address_code.real_estate.trade_district_small_areas を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    -- 01〜09 の道県で先頭の 0 が落ちた 4 桁のことがあるので、5 桁にそろえて結合する
    lpad(city_code, 5, '0') as city_code,
    district_name,
    local_government_code,
    key_code,
    town_code,
    larger_section_town_count
from japan_address_code.real_estate.trade_district_small_areas
