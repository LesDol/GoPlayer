from django.apps import AppConfig


class CatalogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'catalog'
    verbose_name = 'Каталог музыки'

    def ready(self):
        from django.contrib import admin

        admin.site.site_header = 'GoPlayer — Админка'
        admin.site.site_title = 'GoPlayer'
        admin.site.index_title = 'Управление каталогом'
