{# nlftp.railway.passengers_by_station_annual を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    coalesce(station_group_code, station_code) as station_group_code,
    year,
    passenger_count
from nlftp.railway.passengers_by_station_annual
