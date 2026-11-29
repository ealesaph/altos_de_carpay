import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('reservasApp', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='reserva',
            name='usuario',
            field=models.ForeignKey(db_column='id_usuario', on_delete=django.db.models.deletion.PROTECT, related_name='reservas', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='pago',
            name='reserva',
            field=models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.PROTECT, related_name='pagos', to='reservasApp.reserva'),
        ),
        migrations.AddField(
            model_name='reservasector',
            name='reserva',
            field=models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.CASCADE, related_name='sectores_reservados', to='reservasApp.reserva'),
        ),
        migrations.AddField(
            model_name='reservaservicio',
            name='reserva',
            field=models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.CASCADE, related_name='servicios_reservados', to='reservasApp.reserva'),
        ),
        migrations.AddField(
            model_name='review',
            name='evaluado',
            field=models.ForeignKey(db_column='id_evaluado', on_delete=django.db.models.deletion.PROTECT, related_name='reviews_recibidas', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='review',
            name='evaluador',
            field=models.ForeignKey(db_column='id_evaluador', on_delete=django.db.models.deletion.PROTECT, related_name='reviews_emitidas', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='review',
            name='reserva',
            field=models.ForeignKey(db_column='id_reserva', on_delete=django.db.models.deletion.PROTECT, related_name='reviews', to='reservasApp.reserva'),
        ),
        migrations.AddField(
            model_name='reservasector',
            name='sector',
            field=models.ForeignKey(db_column='id_sector', on_delete=django.db.models.deletion.PROTECT, related_name='reservas_sector', to='reservasApp.sector'),
        ),
        migrations.AddField(
            model_name='reservaservicio',
            name='servicio',
            field=models.ForeignKey(db_column='id_servicio', on_delete=django.db.models.deletion.PROTECT, related_name='reservas_servicio', to='reservasApp.servicio'),
        ),
        migrations.AddIndex(
            model_name='reserva',
            index=models.Index(fields=['fecha', 'estado'], name='reserva_fecha_82a429_idx'),
        ),
        migrations.AddConstraint(
            model_name='review',
            constraint=models.UniqueConstraint(fields=('reserva', 'evaluador'), name='uq_review_reserva_evaluador'),
        ),
        migrations.AddConstraint(
            model_name='reservasector',
            constraint=models.UniqueConstraint(fields=('reserva', 'sector'), name='uq_reserva_sector'),
        ),
        migrations.AddConstraint(
            model_name='reservaservicio',
            constraint=models.UniqueConstraint(fields=('reserva', 'servicio'), name='uq_reserva_servicio'),
        ),
    ]
