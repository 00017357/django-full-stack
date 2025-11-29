from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from .models import Sale, OrderItem


# sales stock update

@receiver(pre_save, sender=Sale)
def restore_sale_stock_before_update(sender, instance, **kwargs):
    if instance.pk:
        old_sale = Sale.objects.get(pk=instance.pk)
        old_sale.product.quantity += old_sale.quantity
        old_sale.product.save()


@receiver(post_save, sender=Sale)
def reduce_stock_after_sale(sender, instance, created, **kwargs):
    instance.product.quantity -= instance.quantity
    instance.product.save()


@receiver(post_delete, sender=Sale)
def restore_stock_after_sale_delete(sender, instance, **kwargs):
    instance.product.quantity += instance.quantity
    instance.product.save()



# updating item in stock
@receiver(pre_save, sender=OrderItem)
def restore_order_item_stock_before_update(sender, instance, **kwargs):
    if instance.pk:
        old_item = OrderItem.objects.get(pk=instance.pk)
        old_item.product.quantity += old_item.quantity
        old_item.product.save()


@receiver(post_save, sender=OrderItem)
def reduce_stock_after_order_item_save(sender, instance, created, **kwargs):
    instance.product.quantity -= instance.quantity
    instance.product.save()


@receiver(post_delete, sender=OrderItem)
def restore_stock_after_order_item_delete(sender, instance, **kwargs):
    instance.product.quantity += instance.quantity
    instance.product.save()