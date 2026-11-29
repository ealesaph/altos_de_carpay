from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reservasApp', '0004_bitacora_area_no_contratada'),
    ]

    operations = [
        migrations.AddField(
            model_name='reserva',
            name='cancelada_por',
            field=models.CharField(blank=True, choices=[('Cliente', 'Cliente'), ('Recinto', 'Altos de Carpay')], default='', max_length=10),
        ),
        migrations.AddField(
            model_name='reserva',
            name='devolucion_realizada_en',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='reserva',
            name='fecha_cancelacion',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='reserva',
            name='monto_devolucion',
            field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=10),
        ),
        migrations.AlterField(
            model_name='reserva',
            name='estado',
            field=models.CharField(choices=[('Pendiente', 'Pendiente'), ('En Proceso', 'En Proceso'), ('Confirmado', 'Confirmado'), ('Finalizado', 'Finalizado'), ('Cancelado', 'Cancelado'), ('No se presentó', 'No se presentó')], default='Pendiente', max_length=20),
        ),
    ]
