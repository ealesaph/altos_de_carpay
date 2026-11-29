import django.db.models.deletion
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reservasApp', '0002_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='reserva',
            name='estado',
            field=models.CharField(choices=[('Pendiente', 'Pendiente'), ('En Proceso', 'En Proceso'), ('Confirmado', 'Confirmado'), ('Finalizado', 'Finalizado'), ('Cancelado', 'Cancelado')], default='Pendiente', max_length=20),
        ),
        migrations.CreateModel(
            name='BitacoraIncidencia',
            fields=[
                ('id_incidencia', models.AutoField(primary_key=True, serialize=False)),
                ('titulo', models.CharField(max_length=120)),
                ('descripcion', models.TextField(max_length=2000)),
                ('fecha_creacion', models.DateTimeField(auto_now_add=True)),
                ('autor', models.ForeignKey(db_column='id_autor', on_delete=django.db.models.deletion.PROTECT, related_name='incidencias_registradas', to=settings.AUTH_USER_MODEL)),
                ('reserva', models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.PROTECT, related_name='incidencias', to='reservasApp.reserva')),
            ],
            options={
                'db_table': 'bitacora_incidencia',
                'ordering': ['-fecha_creacion'],
            },
        ),
        migrations.CreateModel(
            name='ValidacionAcceso',
            fields=[
                ('id_validacion', models.AutoField(primary_key=True, serialize=False)),
                ('token_qr', models.CharField(max_length=64)),
                ('tipo_registro', models.CharField(choices=[('Entrada', 'Entrada'), ('Salida', 'Salida')], max_length=10)),
                ('fecha_hora', models.DateTimeField(auto_now_add=True)),
                ('minutos_excedidos', models.IntegerField(default=0)),
                ('cargo_sobretiempo_propuesto', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=10)),
                ('reserva', models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.PROTECT, related_name='validaciones_acceso', to='reservasApp.reserva')),
                ('validado_por', models.ForeignKey(db_column='validado_por', on_delete=django.db.models.deletion.PROTECT, related_name='validaciones_realizadas', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'db_table': 'validacion_acceso',
                'ordering': ['-fecha_hora'],
            },
        ),
    ]
