from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('usuariosApp', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='usuario',
            name='consentimiento_version',
            field=models.CharField(blank=True, default='', max_length=20),
        ),
    ]
