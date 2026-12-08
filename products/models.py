from django.db import models
from django.utils.translation import gettext_lazy as _

class Category(models.Model):
    parent = models.ForeignKey('self', verbose_name = _('دسته بندی والد'), blank = True, null = True, on_delete = models.CASCADE)
    title = models.CharField(_('تایتل'), max_length = 50)
    description = models.TextField(_('توضیح'), blank = True)
    avatar = models.ImageField(_('عکس'), blank = True, upload_to = 'categories/')
    is_enable = models.BooleanField(_('فعال'), default = True)
    created_time = models.DateTimeField(_('تاریخ ثیت'), auto_now_add = True)
    updated_time = models.DateTimeField(_('تاریخ ویرایش'), auto_now = True)


    class Meta:
        db_table = 'categories'
        verbose_name = _('دسته بندی')
        verbose_name_plural = _('دسته بندی')

    def __str__(self):
        return self.title

class Product(models.Model):
    title = models.CharField(_('تایتل'), max_length = 50)
    description = models.TextField(_('توضیح'), blank = True)
    price = models.PositiveBigIntegerField(default=0)
    avatar = models.ImageField(_('عکس'), blank = True, upload_to = 'products/')
    is_enable = models.BooleanField(_('فعال'), default = True)
    categories = models.ManyToManyField(
        Category,
        verbose_name=_('دسته‌بندی‌ها'),
        blank=True)    
    created_time = models.DateTimeField(_('زمان ثبت'), auto_now_add = True)
    updated_time = models.DateTimeField(_('زمان ویرایش'), auto_now = True)
    
    class Meta:
        db_table = 'products'
        verbose_name = _('محصول')
        verbose_name_plural = _('محصول')

    def __str__(self):
        return self.title    
   


class File(models.Model):
        FILE_AUDIO = 'audio'
        FILE_VIDEO = 'video'
        FILE_IMAGE = 'image'
        FILE_PDF = 'pdf'
        FILE_TYPE = [
            (FILE_AUDIO, _('صدا')),
            (FILE_VIDEO, _('ویدیو')),
            (FILE_IMAGE, _('عکس')),
            (FILE_PDF, _('فایل')),
        ]
        product = models.ForeignKey('Product', verbose_name = _('تایتل'), related_name = 'file', on_delete = models.CASCADE)
        title = models.CharField(_('تایتل'), max_length = 50)
        File_type = models.CharField(_('فرمت فایل'), choices = FILE_TYPE, default = FILE_VIDEO)
        file = models.FileField(_('فایل'), upload_to = 'files/%Y/%m/%d/')
        is_enable = models.BooleanField(_('فعال'), default = True)
        created_time = models.DateTimeField(_('تاریخ ثبت'), auto_now_add = True)
        updated_time = models.DateTimeField(_('تاریخ ویرایش'), auto_now = True)
    
        class Meta:
            db_table = 'file'
            verbose_name = _('فایل')
            verbose_name_plural = _('فایل')
            
        def __str__(self):
            return self.title



class FeaturedProduct(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="featured_entry",
        verbose_name="محصول"
    )

    position = models.PositiveIntegerField(
        default=0,
        verbose_name="ترتیب نمایش"
    )

    is_enable = models.BooleanField(
        default=True,
        verbose_name="فعال"
    )

    created_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ افزودن"
    )

    class Meta:
        db_table = "featured_products"
        verbose_name = "محصول محبوب"
        verbose_name_plural = "محبوب‌های دیجینو"
        ordering = ["position", "-created_time"]

    def __str__(self):
        return self.product.title