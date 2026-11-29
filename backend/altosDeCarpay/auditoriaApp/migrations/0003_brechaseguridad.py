import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('auditoriaApp', '0002_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='BrechaSeguridad',
            fields=[
                ('id_brecha', models.AutoField(primary_key=True, serialize=False)),
                ('fecha_deteccion', models.DateTimeField()),
                ('descripcion', models.TextField(max_length=2000)),
                ('datos_afectados', models.CharField(help_text='Ej.: correos y teléfonos de clientes.', max_length=255)),
                ('titulares_afectados', models.PositiveIntegerField(default=0)),
                ('nivel_riesgo', models.CharField(choices=[('Bajo', 'Bajo'), ('Medio', 'Medio'), ('Alto', 'Alto')], default='Medio', max_length=10)),
                ('medidas_adoptadas', models.TextField(blank=True, default='', max_length=2000)),
                ('notificada_agencia', models.BooleanField(default=False)),
                ('fecha_notificacion_agencia', models.DateTimeField(blank=True, null=True)),
                ('notificados_titulares', models.BooleanField(default=False)),
                ('fecha_registro', models.DateTimeField(auto_now_add=True)),
                ('registrada_por', models.ForeignKey(blank=True, db_column='registrada_por', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='brechas_registradas', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'brecha de seguridad',
                'verbose_name_plural': 'brechas de seguridad',
                'db_table': 'brecha_seguridad',
                'ordering': ['-fecha_deteccion'],
            },
        ),
    ]
