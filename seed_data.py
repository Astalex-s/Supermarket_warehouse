"""
Скрипт для добавления тестовых данных в базу данных.
Запуск: python seed_data.py
"""
from flask import Flask
from models import Grocery, db
import sys

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///groceries.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Тестовые данные
TEST_DATA = [
    {
        'name': 'Молоко "Домик в деревне"',
        'description': 'Молоко ультрапастеризованное, 3.2% жирности',
        'weight': '1 л',
        'quantity': 45,
        'price': '85 руб'
    },
    {
        'name': 'Хлеб "Бородинский"',
        'description': 'Хлеб ржано-пшеничный, нарезка',
        'weight': '500 г',
        'quantity': 32,
        'price': '45 руб'
    },
    {
        'name': 'Яйца куриные С1',
        'description': 'Яйца куриные столовые первой категории',
        'weight': '10 шт',
        'quantity': 28,
        'price': '120 руб'
    },
    {
        'name': 'Сахар-песок',
        'description': 'Сахар белый кристаллический',
        'weight': '1 кг',
        'quantity': 15,
        'price': '65 руб'
    },
    {
        'name': 'Масло подсолнечное "Злато"',
        'description': 'Масло подсолнечное рафинированное дезодорированное',
        'weight': '1 л',
        'quantity': 22,
        'price': '95 руб'
    },
    {
        'name': 'Макароны "Макфа"',
        'description': 'Макаронные изделия из твердых сортов пшеницы',
        'weight': '500 г',
        'quantity': 18,
        'price': '55 руб'
    },
    {
        'name': 'Рис "Мистраль"',
        'description': 'Рис длиннозерный шлифованный',
        'weight': '800 г',
        'quantity': 25,
        'price': '110 руб'
    },
    {
        'name': 'Гречка "Агрокультура"',
        'description': 'Крупа гречневая ядрица',
        'weight': '900 г',
        'quantity': 20,
        'price': '75 руб'
    },
    {
        'name': 'Томаты свежие',
        'description': 'Томаты красные, отборные',
        'weight': '1 кг',
        'quantity': 12,
        'price': '180 руб'
    },
    {
        'name': 'Огурцы свежие',
        'description': 'Огурцы грунтовые, средние',
        'weight': '1 кг',
        'quantity': 8,
        'price': '150 руб'
    },
    {
        'name': 'Картофель "Ред Скарлетт"',
        'description': 'Картофель мытый, элитный сорт',
        'weight': '2 кг',
        'quantity': 30,
        'price': '140 руб'
    },
    {
        'name': 'Лук репчатый',
        'description': 'Лук репчатый желтый, отборный',
        'weight': '1 кг',
        'quantity': 35,
        'price': '45 руб'
    },
    {
        'name': 'Морковь столовая',
        'description': 'Морковь свежая, мытая',
        'weight': '1 кг',
        'quantity': 28,
        'price': '55 руб'
    },
    {
        'name': 'Яблоки "Гренни Смит"',
        'description': 'Яблоки зеленые, кисло-сладкие',
        'weight': '1 кг',
        'quantity': 15,
        'price': '120 руб'
    },
    {
        'name': 'Бананы',
        'description': 'Бананы спелые, премиум класс',
        'weight': '1 кг',
        'quantity': 20,
        'price': '130 руб'
    },
    {
        'name': 'Колбаса "Докторская"',
        'description': 'Колбаса вареная высшего сорта',
        'weight': '300 г',
        'quantity': 24,
        'price': '180 руб'
    },
    {
        'name': 'Сыр "Российский"',
        'description': 'Сыр твердый, 50% жирности',
        'weight': '250 г',
        'quantity': 16,
        'price': '220 руб'
    },
    {
        'name': 'Йогурт "Активия"',
        'description': 'Йогурт питьевой с бифидобактериями',
        'weight': '290 г',
        'quantity': 40,
        'price': '65 руб'
    },
    {
        'name': 'Вода минеральная "Ессентуки"',
        'description': 'Вода минеральная лечебно-столовая',
        'weight': '0.5 л',
        'quantity': 50,
        'price': '35 руб'
    },
    {
        'name': 'Чай "Ахмад"',
        'description': 'Чай черный байховый листовой',
        'weight': '100 г',
        'quantity': 14,
        'price': '280 руб'
    }
]


def seed_database(clear_existing=False):
    """Добавление тестовых данных в базу данных.
    
    Args:
        clear_existing: Если True, удаляет существующие данные перед добавлением.
    """
    with app.app_context():
        # Проверка существующих данных
        existing_count = Grocery.query.count()
        
        if existing_count > 0 and not clear_existing:
            print(f'⚠ В базе данных уже есть {existing_count} товар(ов)')
            print('Используйте параметр clear_existing=True для очистки перед добавлением')
            return
        
        # Очистка базы данных (если требуется)
        if clear_existing and existing_count > 0:
            Grocery.query.delete()
            db.session.commit()
            print('✓ Существующие данные удалены')
        
        # Добавление тестовых данных
        print(f'\nДобавление {len(TEST_DATA)} товаров...')
        added_count = 0
        skipped_count = 0
        
        for item_data in TEST_DATA:
            # Проверка на дубликаты по имени
            existing = Grocery.query.filter_by(name=item_data['name']).first()
            if existing:
                if not clear_existing:
                    print(f'  ⚠ Товар "{item_data["name"]}" уже существует, пропускаем')
                    skipped_count += 1
                    continue
            
            grocery = Grocery(**item_data)
            db.session.add(grocery)
            added_count += 1
        
        try:
            db.session.commit()
            print(f'\n✓ Успешно добавлено {added_count} товар(ов)')
            if skipped_count > 0:
                print(f'⚠ Пропущено {skipped_count} товар(ов) (уже существуют)')
            print(f'✓ Всего товаров в базе: {Grocery.query.count()}')
        except Exception as e:
            db.session.rollback()
            print(f'\n✗ Ошибка при добавлении данных: {str(e)}')
            raise


if __name__ == '__main__':
    print('=' * 50)
    print('Скрипт добавления тестовых данных')
    print('=' * 50)
    
    # Проверка аргументов командной строки
    clear_existing = '--clear' in sys.argv or '-c' in sys.argv
    
    if clear_existing:
        print('Режим: очистка и добавление данных')
    else:
        print('Режим: добавление данных (без очистки)')
    
    seed_database(clear_existing=clear_existing)
    print('\nГотово! Запустите приложение: python app.py')
