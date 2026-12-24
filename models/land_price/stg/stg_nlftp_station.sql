{# nlftp.railway.stations を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    coalesce(station_group_code, station_code) as station_group_code,
    geometry
from nlftp.railway.stations
