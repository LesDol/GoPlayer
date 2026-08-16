from django.db import migrations

GENRES = [
    'Рок',
    'Прогрессив-рок',
    'Поп',
    'Джаз',
    'Блюз',
    'Классика',
    'Электроника',
    'Хип-хоп',
    'R&B',
    'Соул',
    'Фолк',
    'Кантри',
    'Метал',
    'Панк',
    'Инди',
    'Альтернатива',
    'Регги',
    'Фанк',
    'Диско',
    'Латино',
    'Эмбиент',
    'Саундтрек',
    'K-pop',
    'Гранж',
    'Техно',
]


def add_genres(apps, schema_editor):
    Genre = apps.get_model('catalog', 'Genre')
    for name in GENRES:
        Genre.objects.get_or_create(name=name)


def remove_genres(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0004_seed_genres_catalogs'),
    ]

    operations = [
        migrations.RunPython(add_genres, remove_genres),
    ]
