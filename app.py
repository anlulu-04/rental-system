from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import Property, User, db, Favorite, ViewHistory
from database import init_db
from sqlalchemy import func, or_
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import os
import random
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://ann:20041103an@localhost/rental_system?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
init_db(app)

# 初始化Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def add_sample_data():
    if not User.query.first():
        sample_user = User(
            username='admin',
            email='admin@example.com',
            phone='13800138000'
        )
        sample_user.set_password('admin123')
        db.session.add(sample_user)
        db.session.commit()
        print("✅ 示例用户创建成功")

    try:
        if not Property.query.first():
            sample_properties = [
                Property(
                    title="现代公寓 - 市中心",
                    description="位于市中心的现代化公寓，交通便利，周边设施齐全。",
                    price=3500,
                    location="市中心",
                    bedrooms=2,
                    bathrooms=1,
                    area=85,
                    property_type="公寓",
                    image_url="https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=400",
                    view_count=156,
                    user_id=1
                ),
                Property(
                    title="舒适家庭住宅",
                    description="适合家庭居住的舒适住宅，带有花园和停车位。",
                    price=4800,
                    location="城西区",
                    bedrooms=3,
                    bathrooms=2,
                    area=120,
                    property_type="住宅",
                    image_url="https://images.unsplash.com/photo-1518780664697-55e3ad937233?w=400",
                    view_count=203,
                    user_id=1
                ),
                Property(
                    title="豪华顶层公寓",
                    description="视野极佳的豪华顶层公寓，配备高端家电和家具。",
                    price=6800,
                    location="滨江区",
                    bedrooms=3,
                    bathrooms=2,
                    area=150,
                    property_type="公寓",
                    image_url="https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=400",
                    view_count=189,
                    user_id=1
                ),
                Property(
                    title="经济型单间公寓",
                    description="适合单身人士的经济型公寓，设施齐全，拎包入住。",
                    price=2200,
                    location="大学城",
                    bedrooms=1,
                    bathrooms=1,
                    area=45,
                    property_type="公寓",
                    image_url="https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=400",
                    view_count=278,
                    user_id=1
                )
            ]
            for prop in sample_properties:
                db.session.add(prop)
            db.session.commit()
            print("✅ 示例房源创建成功")
    except Exception as e:
        print(f"⚠️ 房源数据初始化失败，但应用继续运行: {e}")


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        if User.query.filter_by(username=username).first():
            flash('用户名已存在！', 'error')
            return render_template('register.html')

        new_user = User(username=username, email=email, phone=phone)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash('注册成功！请登录。', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            flash('登录成功！', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误！', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功退出登录。', 'success')
    return redirect(url_for('login'))


@app.route('/profile')
@login_required
def profile():
    # 获取用户的收藏列表
    favorites = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.created_at.desc()).all()

    # 获取用户的浏览历史（最近20条）
    view_histories = ViewHistory.query.filter_by(user_id=current_user.id).order_by(ViewHistory.viewed_at.desc()).limit(
        20).all()

    return render_template('profile.html',
                           user=current_user,
                           favorites=favorites,
                           view_histories=view_histories)


@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    try:
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        current_password = request.form.get('current_password', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        # 验证必填字段
        if not username:
            flash('用户名不能为空！', 'error')
            return redirect(url_for('profile'))

        # 验证当前密码
        if not current_user.check_password(current_password):
            flash('当前密码错误！', 'error')
            return redirect(url_for('profile'))

        # 检查用户名是否已被其他用户使用
        existing_user = User.query.filter(
            User.username == username,
            User.id != current_user.id
        ).first()
        if existing_user:
            flash('该用户名已被其他用户使用！', 'error')
            return redirect(url_for('profile'))

        # 检查邮箱是否已被其他用户使用
        if email:
            existing_email = User.query.filter(
                User.email == email,
                User.id != current_user.id
            ).first()
            if existing_email:
                flash('该邮箱已被其他用户使用！', 'error')
                return redirect(url_for('profile'))

        # 更新基本信息
        current_user.username = username
        current_user.email = email
        current_user.phone = phone

        # 更新密码（如果提供了新密码）
        if new_password:
            if len(new_password) < 6:
                flash('新密码至少需要6个字符！', 'error')
                return redirect(url_for('profile'))

            if new_password != confirm_password:
                flash('新密码和确认密码不匹配！', 'error')
                return redirect(url_for('profile'))

            current_user.set_password(new_password)

        db.session.commit()
        flash('个人信息更新成功！', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'更新失败：{str(e)}', 'error')
        print(f"更新个人信息错误: {e}")

    return redirect(url_for('profile'))


@app.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))

    try:
        total_count = Property.query.count()
        latest_properties = Property.query.order_by(Property.created_at.desc()).limit(6).all()
        popular_properties = Property.query.order_by(Property.view_count.desc()).limit(6).all()

        # 获取所有地区和户型用于筛选
        locations = db.session.query(Property.location).distinct().all()
        locations = [loc[0] for loc in locations if loc[0]]

        property_types = db.session.query(Property.property_type).distinct().all()
        property_types = [pt[0] for pt in property_types if pt[0]]

        return render_template('index.html',
                               total_count=total_count,
                               latest_properties=latest_properties,
                               popular_properties=popular_properties,
                               locations=locations,
                               property_types=property_types)
    except Exception as e:
        print(f"首页查询错误: {e}")
        return render_template('index.html',
                               total_count=0,
                               latest_properties=[],
                               popular_properties=[],
                               locations=[],
                               property_types=[])


@app.route('/add_property', methods=['GET', 'POST'])
@login_required
def add_property():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        price = int(request.form['price'])
        location = request.form['location']
        bedrooms = int(request.form['bedrooms'])
        bathrooms = int(request.form['bathrooms'])
        area = int(request.form['area'])
        property_type = request.form['property_type']
        image_url = request.form.get('image_url', 'https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=400')

        new_property = Property(
            title=title,
            description=description,
            price=price,
            location=location,
            bedrooms=bedrooms,
            bathrooms=bathrooms,
            area=area,
            property_type=property_type,
            image_url=image_url,
            user_id=current_user.id
        )

        db.session.add(new_property)
        db.session.commit()

        flash('房源添加成功！', 'success')
        return redirect(url_for('properties'))

    return render_template('add_property.html')


@app.route('/bulk_upload', methods=['GET', 'POST'])
@login_required
def bulk_upload():
    if request.method == 'POST':
        try:
            locations = ['朝阳区', '东城区', '西城区', '海淀区']
            property_types = ['公寓', '住宅', '别墅']

            new_properties = []

            for i in range(10):
                property_data = Property(
                    title=f"测试房源{i + 1}",
                    description="这是一个测试房源",
                    price=random.randint(2000, 5000),
                    location=random.choice(locations),
                    bedrooms=random.randint(1, 3),
                    bathrooms=random.randint(1, 2),
                    area=random.randint(50, 100),
                    property_type=random.choice(property_types),
                    image_url="https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=400",
                    view_count=random.randint(50, 100),
                    user_id=current_user.id
                )
                new_properties.append(property_data)

            for prop in new_properties:
                db.session.add(prop)
            db.session.commit()

            flash('成功添加测试房源数据！', 'success')
            return redirect(url_for('properties'))

        except Exception as e:
            db.session.rollback()
            flash(f'批量上传失败：{str(e)}', 'error')
            return redirect(url_for('bulk_upload'))

    return render_template('bulk_upload.html')


@app.route('/properties')
@login_required
def properties():
    try:
        # 获取筛选参数
        keyword = request.args.get('keyword', '')
        min_price = request.args.get('min_price', type=int)
        max_price = request.args.get('max_price', type=int)
        min_area = request.args.get('min_area', type=int)
        max_area = request.args.get('max_area', type=int)
        bedrooms = request.args.get('bedrooms', type=int)
        property_type = request.args.get('property_type', '')
        sort_by = request.args.get('sort', 'newest')

        # 基础查询
        query = Property.query

        # 应用筛选条件
        if keyword:
            query = query.filter(or_(
                Property.title.ilike(f'%{keyword}%'),
                Property.description.ilike(f'%{keyword}%'),
                Property.location.ilike(f'%{keyword}%')
            ))

        if min_price is not None:
            query = query.filter(Property.price >= min_price)

        if max_price is not None:
            query = query.filter(Property.price <= max_price)

        if min_area is not None:
            query = query.filter(Property.area >= min_area)

        if max_area is not None:
            query = query.filter(Property.area <= max_area)

        if bedrooms is not None:
            query = query.filter(Property.bedrooms == bedrooms)

        if property_type:
            query = query.filter(Property.property_type == property_type)

        # 应用排序
        if sort_by == 'price_asc':
            query = query.order_by(Property.price.asc())
        elif sort_by == 'price_desc':
            query = query.order_by(Property.price.desc())
        elif sort_by == 'area_desc':
            query = query.order_by(Property.area.desc())
        else:  # newest
            query = query.order_by(Property.created_at.desc())

        properties = query.all()

        # 获取筛选选项
        districts = db.session.query(Property.location).distinct().all()
        districts = [d[0] for d in districts if d[0]]

        property_types = db.session.query(Property.property_type).distinct().all()
        property_types = [pt[0] for pt in property_types if pt[0]]

        return render_template('properties.html',
                               properties=properties,
                               districts=districts,
                               property_types=property_types)
    except Exception as e:
        print(f"房源列表错误: {e}")
        return render_template('properties.html', properties=[])


@app.route('/property/<int:property_id>')
@login_required
def property_detail(property_id):
    try:
        property = db.session.get(Property, property_id)
        if not property:
            flash('房源不存在！', 'error')
            return redirect(url_for('properties'))

        property.view_count += 1

        # 添加浏览历史
        try:
            # 检查是否已有浏览记录
            existing_history = ViewHistory.query.filter_by(
                user_id=current_user.id,
                property_id=property_id
            ).first()

            if existing_history:
                # 更新浏览时间
                existing_history.viewed_at = datetime.utcnow()
            else:
                history = ViewHistory(
                    user_id=current_user.id,
                    property_id=property_id
                )
                db.session.add(history)
        except Exception as e:
            print(f"添加浏览历史错误: {e}")

        db.session.commit()

        # 获取相关房源（同地区）
        related_properties = Property.query.filter(
            Property.location == property.location,
            Property.id != property.id
        ).limit(3).all()

        # 检查是否已收藏
        is_favorited = Favorite.query.filter_by(
            user_id=current_user.id,
            property_id=property_id
        ).first() is not None

        return render_template('property_detail.html',
                               property=property,
                               related_properties=related_properties,
                               is_favorited=is_favorited)
    except Exception as e:
        db.session.rollback()
        print(f"房源详情错误: {e}")
        flash('获取房源信息失败！', 'error')
        return redirect(url_for('properties'))


# 修复收藏功能路由
@app.route('/favorite/add/<int:property_id>', methods=['POST'])
@login_required
def add_favorite(property_id):
    try:
        # 检查房源是否存在
        property = db.session.get(Property, property_id)
        if not property:
            return jsonify({'success': False, 'message': '房源不存在！'}), 404

        # 检查是否已经收藏
        existing_favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            property_id=property_id
        ).first()

        if existing_favorite:
            return jsonify({'success': False, 'message': '该房源已在收藏列表中！'}), 400

        # 创建收藏记录
        favorite = Favorite(
            user_id=current_user.id,
            property_id=property_id
        )
        db.session.add(favorite)
        db.session.commit()

        return jsonify({'success': True, 'message': '已添加到收藏列表！'})

    except Exception as e:
        db.session.rollback()
        print(f"收藏错误: {e}")
        return jsonify({'success': False, 'message': '收藏失败，请重试！'}), 500


@app.route('/favorite/remove/<int:property_id>', methods=['POST'])
@login_required
def remove_favorite(property_id):
    try:
        # 查找收藏记录
        favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            property_id=property_id
        ).first()

        if not favorite:
            return jsonify({'success': False, 'message': '未找到收藏记录！'}), 404

        # 删除收藏记录
        db.session.delete(favorite)
        db.session.commit()

        return jsonify({'success': True, 'message': '已取消收藏！'})

    except Exception as e:
        db.session.rollback()
        print(f"取消收藏错误: {e}")
        return jsonify({'success': False, 'message': '取消收藏失败，请重试！'}), 500


# 删除收藏记录（通过收藏ID）
@app.route('/favorite/delete/<int:favorite_id>', methods=['POST'])
@login_required
def delete_favorite(favorite_id):
    try:
        favorite = db.session.get(Favorite, favorite_id)

        if not favorite:
            return jsonify({'success': False, 'message': '收藏记录不存在！'}), 404

        # 确保用户只能删除自己的收藏记录
        if favorite.user_id != current_user.id:
            return jsonify({'success': False, 'message': '无权操作！'}), 403

        db.session.delete(favorite)
        db.session.commit()

        return jsonify({'success': True, 'message': '收藏记录已删除！'})

    except Exception as e:
        db.session.rollback()
        print(f"删除收藏记录错误: {e}")
        return jsonify({'success': False, 'message': '删除失败，请重试！'}), 500


# 删除浏览记录
@app.route('/history/delete/<int:history_id>', methods=['POST'])
@login_required
def delete_view_history(history_id):
    try:
        history = db.session.get(ViewHistory, history_id)

        if not history:
            return jsonify({'success': False, 'message': '浏览记录不存在！'}), 404

        # 确保用户只能删除自己的浏览记录
        if history.user_id != current_user.id:
            return jsonify({'success': False, 'message': '无权操作！'}), 403

        db.session.delete(history)
        db.session.commit()

        return jsonify({'success': True, 'message': '浏览记录已删除！'})

    except Exception as e:
        db.session.rollback()
        print(f"删除浏览记录错误: {e}")
        return jsonify({'success': False, 'message': '删除失败，请重试！'}), 500


# API接口
@app.route('/api/stats')
@login_required
def get_stats():
    try:
        total_properties = Property.query.count()
        avg_price = db.session.query(func.avg(Property.price)).scalar() or 0
        return jsonify({
            'total_properties': total_properties,
            'avg_price': round(avg_price, 2)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/properties')
@login_required
def api_properties():
    try:
        properties = Property.query.all()
        properties_data = []
        for prop in properties:
            properties_data.append({
                'id': prop.id,
                'title': prop.title,
                'price': prop.price,
                'location': prop.location
            })
        return jsonify(properties_data)
    except Exception as e:
        return jsonify([])


# 添加调试路由，查看所有房源ID
@app.route('/debug/properties')
@login_required
def debug_properties():
    properties = Property.query.all()
    result = []
    for prop in properties:
        result.append({
            'id': prop.id,
            'title': prop.title,
            'location': prop.location
        })
    return jsonify(result)


if __name__ == '__main__':
    print("🚀 启动租赁系统应用...")
    with app.app_context():
        add_sample_data()
    print("✅ 应用启动完成，访问 http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)