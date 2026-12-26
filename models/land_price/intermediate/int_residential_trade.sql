{# 住宅地の更地の取引。一番新しい四半期までの 24 四半期 (6 年) 分。
   隣地の購入・関係者間の取引など、事情が書かれた取引は価格が相場から外れるので使わない。
   period は四半期の通し番号 (年 × 4 + 四半期 − 1)。推計が並び順で変わらないように、並びを決めておく #}

with trade as (
    select city_code, district_name, year * 4 + quarter - 1 as period, unit_price
    from {{ ref('stg_reinfolib_trade_prices') }}
    where property_type = '宅地(土地)'
      and region = '住宅地'
      and remarks = ''
      and unit_price > 0
)

select city_code, district_name, period, unit_price
from trade
where period > (select max(period) from trade) - 24
order by all
