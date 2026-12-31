"""Fill the homepage slider with four slides. Edit them in the admin panel."""
from django.db import migrations

PHOTO = 'https://images.unsplash.com/photo-{}?w=2000&q=80&auto=format'

SLIDES = [
    # headline, text, button, product to link to (if it exists), otherwise this link, photo, text side, focus
    ('Jordan 1 Retro High', 'The high-top that started it all.', 'Shop Jordan 1', 'Jordan 1 Retro High',
     '/shop/?category=sports', '1552346154-21d32810aba3', 'right', (62, 78)),
    ('Made for the street', 'Colour that gets noticed at every crossing.', 'Shop sneakers', None,
     '/shop/?category=sneakers', '1514989940723-e8e51635b782', 'right', (48, 88)),
    ('Run the night', 'Light, cushioned shoes for every run.', 'Shop sports', None,
     '/shop/?category=sports', '1518002171953-a080ee817e1f', 'left', (57, 48)),
    ('Boots for any road', 'Tough leather and soles that grip.', 'Shop boots', None,
     '/shop/?category=boots', '1605812860427-4024433a70fd', 'left', (45, 56)),
]


def add_slides(apps, schema_editor):
    HeroSlide = apps.get_model('shop', 'HeroSlide')
    Product = apps.get_model('shop', 'Product')
    for position, (headline, text, button, name, link, photo, side, focus) in enumerate(SLIDES, start=1):
        product = Product.objects.filter(name=name, is_active=True).first() if name else None
        HeroSlide.objects.create(
            headline=headline, text=text, button_label=button,
            link=f'/product/{product.slug}/' if product else link,
            image_url=PHOTO.format(photo), text_position=side,
            focus_x=focus[0], focus_y=focus[1], position=position)


class Migration(migrations.Migration):

    dependencies = [('shop', '0004_hero_slides')]

    operations = [migrations.RunPython(add_slides, migrations.RunPython.noop)]
