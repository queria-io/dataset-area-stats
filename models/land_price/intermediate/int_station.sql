{# 駅グループ (乗り換えのできる駅) ごとの位置と、1 日の乗降客数。乗降客数は路線の合計で、2019 年度以降の一番新しい値 #}

with passenger as (
    select station_group_code, year, sum(passenger_count) as passenger_count
    from {{ ref('stg_nlftp_station_passenger') }}
    where passenger_count > 0 and year >= 2019
    group by all
),

latest as (
    select station_group_code, arg_max(passenger_count, year) as passenger_count
    from passenger
    group by station_group_code
)

select
    s.station_group_code,
    avg(st_x(st_centroid(s.geometry))) as longitude,
    avg(st_y(st_centroid(s.geometry))) as latitude,
    any_value(l.passenger_count) as passenger_count
from {{ ref('stg_nlftp_station') }} s
left join latest l using (station_group_code)
where s.geometry is not null
group by s.station_group_code
order by s.station_group_code
