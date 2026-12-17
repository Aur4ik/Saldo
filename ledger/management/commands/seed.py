from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.utils.timezone import localdate
from ledger.models import Category, Entry


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, **options):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin','admin@example.com','ExamAdmin!47')
        examples = [
            ('Кофе с собой','Еда',1200,0),
            ('Такси домой','Транспорт',2300,1),
            ('Дизайн афиши','Фриланс',-45000,2),
            ('Кофе и завтрак','Еда',3500,3),
            ('Абонемент','Спорт',18000,5),
            ('Продукты','Еда',15000,7),
            ('Зарплата','Работа',-300000,12),
            ('Аренда квартиры','Дом',110000,14),
            ('Билеты в кино','Досуг',5000,34),
        ]
        for name, factor in [('dana',1),('arman',2)]:
            if User.objects.filter(username=name).exists():
                continue
            user = User.objects.create_user(name, name+'@example.com','DemoWallet!47')
            for title, category, amount, days in examples:
                group, _ = Category.objects.get_or_create(name=category)
                Entry.objects.create(owner=user, title=title, category=group,
                                     amount=abs(amount)*factor, kind='in' if amount < 0 else 'out',
                                     date=localdate()-timedelta(days=days))
