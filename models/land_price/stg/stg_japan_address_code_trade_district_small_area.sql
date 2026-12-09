{# japan_address_code.real_estate.trade_district_small_areas を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    city_code,
    district_name,
    local_government_code,
    key_code,
    town_code,
    larger_section_town_count
from japan_address_code.real_estate.trade_district_small_areas
