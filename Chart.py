import pandas as pd
import folium
from folium.plugins import MarkerCluster
import re  # 引入正则表达式库

# 加载数据
file_path = "/Users/lizzy/Documents/锂电池_20250406-1746_FromTB.xlsx"  # 替换为你的文件路径
data = pd.read_excel(file_path)
file_path2 = '/Users/lizzy/Downloads/全国县级以上地名代码及经纬度-6.xls'
locationdata = pd.read_excel(file_path2)

# 数据预处理：确保价格、销量、经纬度列是数值类型
data['Price'] = pd.to_numeric(data['Price'], errors='coerce')
data['Deal'] = pd.to_numeric(data['Deal'], errors='coerce')
locationdata['东经'] = pd.to_numeric(locationdata['东经'], errors='coerce')
locationdata['北纬'] = pd.to_numeric(locationdata['北纬'], errors='coerce')

# 清洗城市名：去除多余的空格
data['Location_clean'] = data['Location'].str.strip()
locationdata['Location_clean'] = locationdata['地名'].str.strip().replace(' +', ' ', regex=True)

# 删除任何关键字段为空的行
data.dropna(subset=['Price', 'Deal', 'Location_clean'], inplace=True)

# 合并两个数据集，使用清洗后的城市名进行合并
merged_data = pd.merge(data, locationdata, on='Location_clean', how='left')

# 删除缺少经纬度的行
merged_data.dropna(subset=['东经', '北纬'], inplace=True)

# 计算每个城市的销量和售价的乘积总和
city_sales_value = merged_data.groupby('Location_clean').apply(lambda x: (x['Deal'] * x['Price']).sum()).reset_index()
city_sales_value.columns = ['Location_clean', 'sales_value_sum']

# 将计算的销量乘售价总和合并到 merged_data
merged_data = merged_data.merge(city_sales_value, on='Location_clean', how='left')

# 创建地图（中国中部视角）
m = folium.Map(location=[34.5, 113.5], zoom_start=5, tiles="cartodb positron")

# 添加聚合点图层
marker_cluster = MarkerCluster().add_to(m)

# 调整圆圈大小因子，使其与销量*价格总和成比例
for _, row in merged_data.iterrows():
    # 检查经纬度是否正确
    print(f"城市: {row['Location_clean']}, 经度: {row['东经']}, 纬度: {row['北纬']}, 销售总和: {row['sales_value_sum']}")
    
    # 判断圆圈的半径
    circle_radius = max(row['sales_value_sum'] / 100000, 6)  # 调整大小因子

    folium.CircleMarker(
        location=[row['北纬'], row['东经']],  # 使用经纬度
        radius=circle_radius,  # 根据城市销售总和计算半径
        color='red',  # 圆圈颜色为红色
        fill=True,
        fill_color='red',  # 填充颜色为红色
        fill_opacity=0.6,
        popup=f"{row['Location_clean']}\n销售总和: {row['sales_value_sum']}\n销量: {row['Deal']}\n价格: {row['Price']}"
    ).add_to(marker_cluster)

# 保存为 HTML 文件
m.save("city_sales_map_with_value.html")
