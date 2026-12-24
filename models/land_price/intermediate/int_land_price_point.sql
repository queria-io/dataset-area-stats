{# 地価公示・地価調査の、それぞれ一番新しい年の地点。用途地域と容積率は、地点が入る区域のもの (重なるときは容積率の高いほう)。
   推計が並び順で変わらないように、並びを決めておく #}

with point as (
    select point_id, land_price_type, year, current_price as price, use_category, longitude, latitude
    from {{ ref('stg_reinfolib_land_prices') }}
    where current_price > 0
    qualify year = max(year) over (partition by land_price_type)
),

zone as (
    select
        p.point_id,
        p.land_price_type,
        arg_max(z.use_district_code, z.floor_area_ratio) as use_district_code,
        max(z.floor_area_ratio) as floor_area_ratio
    from point p
    join {{ ref('stg_reinfolib_use_district') }} z on st_intersects(z.geom, st_point(p.longitude, p.latitude))
    group by all
)

select p.*, z.use_district_code, z.floor_area_ratio
from point p
left join zone z using (point_id, land_price_type)
order by p.land_price_type, p.point_id, p.latitude, p.longitude
