{# 南と西から数えたメッシュの番号 (緯度 1/480 度、経度 1/320 度ごと) から、4 分の 1 地域メッシュのコード (10 桁) を作る #}
{% macro mesh_250m_code(row_index, column_index) -%}
    concat(
        {{ row_index }} // 320, {{ column_index }} // 320 - 100,
        {{ row_index }} % 320 // 40, {{ column_index }} % 320 // 40,
        {{ row_index }} % 40 // 4, {{ column_index }} % 40 // 4,
        {{ row_index }} % 4 // 2 * 2 + {{ column_index }} % 4 // 2 + 1,
        {{ row_index }} % 2 * 2 + {{ column_index }} % 2 + 1
    )
{%- endmacro %}
