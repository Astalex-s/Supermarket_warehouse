from flask import Flask
from models import Grocery, db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///groceries.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

if __name__ == '__main__':
    with app.app_context():
        # Создание всех таблиц
        db.create_all()
        print('✓ База данных успешно создана')
        print('✓ Таблицы созданы')
        
        # Проверка существующих записей
        count = Grocery.query.count()
        if count > 0:
            print(f'✓ В базе данных уже есть {count} товар(ов)')
        else:
            print('ℹ База данных пуста. Используйте seed_data.py для добавления тестовых данных.')
