{# plateau.buildings.buildings を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    city_code,
    small_area_code as key_code,
    usage,
    year_of_construction,
    survey_year,
    source_year
from plateau.buildings.buildings
