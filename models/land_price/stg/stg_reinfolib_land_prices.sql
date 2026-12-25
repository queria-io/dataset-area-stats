{# reinfolib.real_estate.land_prices を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ。
   林地の価格は 10 アールあたりで、ほかの用途（1 ㎡あたり）と単位が違うので除く #}

select
    point_id,
    land_price_type,
    longitude,
    latitude,
    year,
    current_price,
    change_rate,
    use_category
from reinfolib.real_estate.land_prices
where use_category is distinct from '林地'
