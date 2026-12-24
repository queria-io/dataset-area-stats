{# e_stat.census.population_by_mesh_250m を読む。Queria の公開データセットの表をこのデータセットの raw とみなし、使う列だけを選ぶ #}

select
    mesh_code,
    item_code,
    value,
    suppression
from e_stat.census.population_by_mesh_250m
