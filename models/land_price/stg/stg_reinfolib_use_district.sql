{# reinfolib.urban_planning.use_districts を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    use_district_code,
    floor_area_ratio,
    geom
from reinfolib.urban_planning.use_districts
where geom is not null
