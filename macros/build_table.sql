{# 公開しない、ビルドの間だけ使う途中の表 (メモリ上のデータベースなどに置く表) のマテリアライゼーション。
   作り方は table と同じ。公開する表と見分けられるように、名前を分ける #}
{% materialization build_table, adapter='duckdb' %}
  {{ return(materialization_table_duckdb()) }}
{% endmaterialization %}
