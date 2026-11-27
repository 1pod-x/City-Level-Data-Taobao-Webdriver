import pandas as pd
import folium
from folium.plugins import MarkerCluster

# 加载数据
file_path = "/Users/lizzy/Documents/锂电池_20250406-1746_FromTB.xlsx"
data = pd.read_excel(file_path)
file_path2 = '/Users/lizzy/Downloads/全国县级以上地名代码及经纬度-6.xls'
locationdata = pd.read_excel(file_path2)

# 数据预处理
data['Price'] = pd.to_numeric(data['Price'], errors='coerce')
data['Deal'] = pd.to_numeric(data['Deal'], errors='coerce')
locationdata['东经'] = pd.to_numeric(locationdata['东经'], errors='coerce')
locationdata['北纬'] = pd.to_numeric(locationdata['北纬'], errors='coerce')

# 清洗城市名
data['Location_clean'] = data['Location'].str.strip()
locationdata['Location_clean'] = locationdata['地名'].str.strip().replace(' +', ' ', regex=True)

# 删除关键字段为空的行并合并
data.dropna(subset=['Price', 'Deal', 'Location_clean'], inplace=True)
merged_data = pd.merge(data, locationdata, on='Location_clean', how='left')
merged_data.dropna(subset=['东经', '北纬'], inplace=True)

# 计算销售总和
merged_data['row_value'] = merged_data['Deal'] * merged_data['Price']
city_sales_value = merged_data.groupby('Location_clean')['row_value'].sum().reset_index(name='sales_value_sum')
merged_data = merged_data.merge(city_sales_value, on='Location_clean', how='left')


# ================= 以下仅地图部分做了修改 =================

# ✅ 修改 1：瓦片 URL 修正（原来拼接成了 "https://webrd02.is.://autonavi.com..."，请求不到瓦片）
amap_url = (
    "https://webrd02.is.autonavi.com/appmaptile"
    "?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}"
)

m = folium.Map(
    location=[34.5, 113.5],
    zoom_start=5,
    tiles=amap_url,
    attr="高德地图",
    max_zoom=18,         
)

marker_cluster = MarkerCluster().add_to(m)

for _, row in merged_data.iterrows():
    circle_radius = min(max(row['sales_value_sum'] / 100000, 6), 30)

    folium.CircleMarker(
        location=[row['北纬'], row['东经']],
        radius=circle_radius,
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.6,
        popup=folium.Popup(
            f"{row['Location_clean']}<br>销售总和: {row['sales_value_sum']:.2f}<br>销量: {row['Deal']}<br>价格: {row['Price']}",
            max_width=250
        )
    ).add_to(marker_cluster)

m.save("city_sales_map_with_value.html")
print("地图已成功保存为 city_sales_map_with_value.html")