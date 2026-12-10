{# reinfolib.real_estate.trade_prices を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    city_code,
    district_name,
    year,
    unit_price,
    property_type
from reinfolib.real_estate.trade_prices
