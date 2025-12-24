from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
from models import db, Grocery
from sqlalchemy import or_, func

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///groceries.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
db.init_app(app)


def validate_grocery_data(name, description, weight, quantity, price):
    """Валидация данных товара."""
    errors = []
    
    if not name or not name.strip():
        errors.append("Наименование не может быть пустым")
    elif len(name.strip()) > 100:
        errors.append("Наименование слишком длинное (максимум 100 символов)")
    
    if not description or not description.strip():
        errors.append("Описание не может быть пустым")
    elif len(description.strip()) > 250:
        errors.append("Описание слишком длинное (максимум 250 символов)")
    
    if not weight or not weight.strip():
        errors.append("Вес не может быть пустым")
    elif len(weight.strip()) > 50:
        errors.append("Вес слишком длинный (максимум 50 символов)")
    
    try:
        qty = int(quantity)
        if qty < 0:
            errors.append("Количество не может быть отрицательным")
    except (ValueError, TypeError):
        errors.append("Количество должно быть целым числом")
    
    if not price or not price.strip():
        errors.append("Цена не может быть пустой")
    elif len(price.strip()) > 50:
        errors.append("Цена слишком длинная (максимум 50 символов)")
    
    return errors


def get_statistics():
    """Получение статистики по товарам."""
    total_items = Grocery.query.count()
    total_quantity = db.session.query(func.sum(Grocery.quantity)).scalar() or 0
    low_stock = Grocery.query.filter(Grocery.quantity < 10).count()
    out_of_stock = Grocery.query.filter(Grocery.quantity == 0).count()
    
    return {
        'total_items': total_items,
        'total_quantity': total_quantity,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock
    }


@app.route('/', methods=['GET'])
def index():
    """Главная страница со списком товаров."""
    try:
        search_query = request.args.get('search', '').strip()
        sort_by = request.args.get('sort', 'id')  # id, name, quantity
        order = request.args.get('order', 'desc')  # asc, desc
        
        query = Grocery.query
        
        # Поиск
        if search_query:
            query = query.filter(
                or_(
                    Grocery.name.ilike(f'%{search_query}%'),
                    Grocery.description.ilike(f'%{search_query}%')
                )
            )
        
        # Сортировка
        if sort_by == 'name':
            order_by = Grocery.name.asc() if order == 'asc' else Grocery.name.desc()
        elif sort_by == 'quantity':
            order_by = Grocery.quantity.asc() if order == 'asc' else Grocery.quantity.desc()
        else:
            order_by = Grocery.id.asc() if order == 'asc' else Grocery.id.desc()
        
        groceries = query.order_by(order_by).all()
        statistics = get_statistics()
        
        return render_template('index.html', 
                             groceries=groceries, 
                             statistics=statistics,
                             search_query=search_query,
                             sort_by=sort_by,
                             order=order)
    except Exception as e:
        flash(f'Ошибка при загрузке товаров: {str(e)}', 'danger')
        return render_template('index.html', groceries=[], statistics=get_statistics())


@app.route('/grocery/<int:grocery_id>')
def view_grocery(grocery_id):
    """Просмотр детальной информации о товаре."""
    try:
        grocery = Grocery.query.get_or_404(grocery_id)
        return render_template('view.html', grocery=grocery)
    except Exception as e:
        flash(f'Ошибка при загрузке товара: {str(e)}', 'danger')
        return redirect(url_for('index'))


@app.route('/add', methods=['GET', 'POST'])
def add():
    """Добавление нового товара."""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            desc = request.form.get('description', '').strip()
            weight = request.form.get('weight', '').strip()
            quantity = request.form.get('quantity', '').strip()
            price = request.form.get('price', '').strip()
            
            # Валидация данных
            errors = validate_grocery_data(name, desc, weight, quantity, price)
            if errors:
                return render_template('add.html', errors=errors, 
                                     name=name, description=desc, 
                                     weight=weight, quantity=quantity, price=price)
            
            # Создание нового товара
            new_item = Grocery(
                name=name,
                description=desc,
                weight=weight,
                quantity=int(quantity),
                price=price
            )
            
            db.session.add(new_item)
            db.session.commit()
            flash('Товар успешно добавлен!', 'success')
            return redirect(url_for('index'))
            
        except ValueError as e:
            flash(f'Ошибка валидации: {str(e)}', 'danger')
            return render_template('add.html', 
                                 name=request.form.get('name', ''),
                                 description=request.form.get('description', ''),
                                 weight=request.form.get('weight', ''),
                                 quantity=request.form.get('quantity', ''),
                                 price=request.form.get('price', ''))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при добавлении товара: {str(e)}', 'danger')
            return render_template('add.html', 
                                 name=request.form.get('name', ''),
                                 description=request.form.get('description', ''),
                                 weight=request.form.get('weight', ''),
                                 quantity=request.form.get('quantity', ''),
                                 price=request.form.get('price', ''))
    
    return render_template('add.html')


@app.route('/edit/<int:grocery_id>', methods=['GET', 'POST'])
def edit(grocery_id):
    """Редактирование товара."""
    grocery = Grocery.query.get_or_404(grocery_id)
    
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            desc = request.form.get('description', '').strip()
            weight = request.form.get('weight', '').strip()
            quantity = request.form.get('quantity', '').strip()
            price = request.form.get('price', '').strip()
            
            # Валидация данных
            errors = validate_grocery_data(name, desc, weight, quantity, price)
            if errors:
                return render_template('edit.html', grocery=grocery, errors=errors,
                                     name=name, description=desc,
                                     weight=weight, quantity=quantity, price=price)
            
            # Обновление товара
            grocery.name = name
            grocery.description = desc
            grocery.weight = weight
            grocery.quantity = int(quantity)
            grocery.price = price
            
            db.session.commit()
            flash('Товар успешно обновлен!', 'success')
            return redirect(url_for('view_grocery', grocery_id=grocery.id))
            
        except ValueError as e:
            flash(f'Ошибка валидации: {str(e)}', 'danger')
            return render_template('edit.html', grocery=grocery,
                                 name=request.form.get('name', ''),
                                 description=request.form.get('description', ''),
                                 weight=request.form.get('weight', ''),
                                 quantity=request.form.get('quantity', ''),
                                 price=request.form.get('price', ''))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении товара: {str(e)}', 'danger')
            return render_template('edit.html', grocery=grocery,
                                 name=request.form.get('name', ''),
                                 description=request.form.get('description', ''),
                                 weight=request.form.get('weight', ''),
                                 quantity=request.form.get('quantity', ''),
                                 price=request.form.get('price', ''))
    
    return render_template('edit.html', grocery=grocery)


@app.route('/delete/<int:grocery_id>', methods=['POST'])
def delete(grocery_id):
    """Удаление товара."""
    try:
        grocery = Grocery.query.get_or_404(grocery_id)
        grocery_name = grocery.name
        
        db.session.delete(grocery)
        db.session.commit()
        flash(f'Товар "{grocery_name}" успешно удален!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Ошибка при удалении товара: {str(e)}', 'danger')
    
    return redirect(url_for('index'))


@app.route('/api/groceries', methods=['GET'])
def api_groceries():
    """API endpoint для получения списка товаров в JSON формате."""
    try:
        groceries = Grocery.query.all()
        return jsonify([grocery.to_dict() for grocery in groceries])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Обработка ошибки 404."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Обработка ошибки 500."""
    db.session.rollback()
    return render_template('500.html'), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
