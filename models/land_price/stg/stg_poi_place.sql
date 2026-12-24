{# poi.places.places を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    latitude,
    longitude,
    industry_code,
    status,
    registry_unlisted
from poi.places.places
