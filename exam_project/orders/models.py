from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('processing', 'В обработке'),
        ('shipped', 'Отправлен'),
        ('delivered', 'Доставлен'),
    ]

    customer_name = models.CharField(max_length=200, verbose_name="Имя клиента")
    product_name = models.CharField(max_length=200, verbose_name="Название товара")
    quantity = models.PositiveIntegerField(verbose_name="Количество")
    order_date = models.DateField(default=timezone.now, verbose_name="Дата заказа")
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.id} — {self.customer_name}"

    def clean(self):
        # Проверка, что имя клиента не пустое
        if not self.customer_name or self.customer_name.strip() == '':
            raise ValidationError({'customer_name': 'Имя клиента не может быть пустым.'})
        
        # Проверка, что название товара не пустое
        if not self.product_name or self.product_name.strip() == '':
            raise ValidationError({'product_name': 'Название товара не может быть пустым.'})
        
        # PositiveIntegerField сам проверяет quantity > 0,
        # но дополнительная проверка не помешает
        if self.quantity is not None and self.quantity <= 0:
            raise ValidationError({'quantity': 'Количество должно быть больше нуля.'})
        
        # Проверка, что дата заказа не в будущем
        if self.order_date and self.order_date > timezone.now().date():
            raise ValidationError({'order_date': 'Дата заказа не может быть в будущем.'})
        
        # Проверка, что статус из допустимых значений
        valid_statuses = [choice[0] for choice in self.STATUS_CHOICES]
        if self.status not in valid_statuses:
            raise ValidationError({'status': f'Статус должен быть одним из: {", ".join(valid_statuses)}.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)