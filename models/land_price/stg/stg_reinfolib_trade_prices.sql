{# reinfolib.real_estate.trade_prices を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    -- 01〜09 の道県で先頭の 0 が落ちた 4 桁のことがあるので、5 桁にそろえて結合する
    lpad(city_code, 5, '0') as city_code,
    district_name,
    year,
    quarter,
    unit_price,
    property_type,
    region,
    remarks
from reinfolib.real_estate.trade_prices
