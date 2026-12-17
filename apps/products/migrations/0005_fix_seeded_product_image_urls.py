from django.db import migrations


BROKEN_IMAGE_URLS = {
    'https://cdn.dummyjson.com/products/images/tops/Blue%20Women%27s%20Handbag/thumbnail.png':
        'https://cdn.dummyjson.com/product-images/tops/blue-frock/thumbnail.webp',
    'https://cdn.dummyjson.com/products/images/skin-care/Skin%20Beauty%20Serum/thumbnail.png':
        'https://cdn.dummyjson.com/product-images/skin-care/attitude-super-leaves-hand-soap/thumbnail.webp',
}


def fix_seeded_product_image_urls(apps, schema_editor):
    Product = apps.get_model('products', 'Product')
    products = Product.objects.using(schema_editor.connection.alias)
    for old_url, new_url in BROKEN_IMAGE_URLS.items():
        products.filter(image_url=old_url).update(image_url=new_url)
        products.filter(thumbnail=old_url).update(thumbnail=new_url)


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0004_product_feature_bullets_product_short_description'),
    ]

    operations = [
        migrations.RunPython(fix_seeded_product_image_urls, migrations.RunPython.noop),
    ]
