import random
from datetime import datetime, timedelta

# 定义数据选项
districts = ['朝阳区', '海淀区', '西城区', '东城区', '丰台区', '石景山区', '通州区', '大兴区']
locations = {
    '朝阳区': ['国贸', '望京', '三里屯', 'CBD', '朝阳公园', '团结湖'],
    '海淀区': ['中关村', '五道口', '上地', '西二旗', '学院路', '万柳'],
    '西城区': ['金融街', '西单', '什刹海', '德胜门', '月坛'],
    '东城区': ['王府井', '东单', '前门', '天坛', '崇文门'],
    '丰台区': ['方庄', '刘家窑', '宋家庄', '草桥', '丽泽'],
    '石景山区': ['八角', '古城', '苹果园', '鲁谷', '老山'],
    '通州区': ['运河', '梨园', '九棵树', '北苑', '武夷花园'],
    '大兴区': ['黄村', '西红门', '亦庄', '旧宫', '瀛海']
}
adjectives = ['精装', '豪华', '舒适', '经济', '温馨', '简约', '时尚', '经典']
room_types = ['一居室', '两居室', '三居室', '四居室', '公寓', '住宅', '别墅']
property_types = ['公寓', '住宅', '别墅', 'loft', '合租房', '整租房']
floors = ['低层', '中层', '高层', '顶层']
orientations = ['南', '北', '东', '西', '东南', '西南', '东北', '西北']
surnames = ['王', '李', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴']
titles = ['先生', '女士']
features = ['交通便利', '环境优美', '生活设施齐全', '近地铁站', '学区房', '商圈核心']
decorations = ['精装修', '简单装修', '豪华装修']
facilities = ['拎包入住', '家电齐全', '可随时看房']

# 生成 SQL 文件
with open('bulk_data.sql', 'w', encoding='utf-8') as f:
    f.write('-- 批量插入 20,000 条房源数据\n')
    f.write('-- 生成时间: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '\n\n')

    # 分批插入，每批 1000 条
    for batch in range(20):
        f.write(f'-- 第 {batch + 1} 批数据 ({(batch) * 1000 + 1} - {(batch + 1) * 1000})\n')
        f.write(
            'INSERT INTO properties (title, description, price, location, district, bedrooms, bathrooms, area, property_type, floor, orientation, has_elevator, is_furnished, contact_name, contact_phone, image_url, created_at) VALUES\n')

        for i in range(1000):
            if i > 0:
                f.write(',\n')

            district = random.choice(districts)
            location = random.choice(locations[district])
            adjective = random.choice(adjectives)
            room_type = random.choice(room_types)
            property_type = random.choice(property_types)
            floor = random.choice(floors)
            orientation = random.choice(orientations)
            surname = random.choice(surnames)
            title = random.choice(titles)
            feature = random.choice(features)
            decoration = random.choice(decorations)
            facility = random.choice(facilities)

            # 生成标题
            property_title = f"{district}{location}{adjective}{room_type}"

            # 生成描述
            description = f"这是一套位于{district}{location}的优质房源，{feature}，{decoration}，{facility}。"

            # 生成其他数据
            price = random.randint(2000, 15000)
            bedrooms = random.randint(1, 4)
            bathrooms = random.randint(1, 3)
            area = random.randint(30, 200)
            has_elevator = random.randint(0, 1)
            is_furnished = random.randint(0, 1)
            contact_name = f"{surname}{title}"
            contact_phone = f"138{random.randint(10000000, 99999999)}"

            # 随机日期（过去一年内）
            days_ago = random.randint(1, 365)
            created_at = f"DATE_SUB(NOW(), INTERVAL {days_ago} DAY)"

            f.write(
                f"('{property_title}', '{description}', {price}, '{location}', '{district}', {bedrooms}, {bathrooms}, {area}, '{property_type}', '{floor}', '{orientation}', {has_elevator}, {is_furnished}, '{contact_name}', '{contact_phone}', 'https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80', {created_at})")

        f.write(';\n\n')

    print("SQL 文件生成完成！")

print("运行以下命令导入数据：")
print("mysql -u ann -p rental_system < bulk_data.sql")