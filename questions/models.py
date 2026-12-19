from django.db import models
from django.utils import timezone


class Product(models.Model):
    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    product_name = models.CharField(null=True, blank=True)

    def __str__(self):
        return self.product_name


class Company(models.Model):
    company_name = models.CharField(max_length=100)

    products = models.ManyToManyField(
            Product, related_name='companies',
            through='CompanyProduct', blank=True
    )
    release_date = models.DateField(default=timezone.now)

    def __str__(self):
        return self.company_name


class Companyproduct(models.Model):
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name='company_products'
    )

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name='product_companies'
    )

    product_price = models.DecimalField(max_digits=7, decimal_places=2)

    def __str__(self):
        return f'{self.company} - {self.product} - {self.company.release_date}'
