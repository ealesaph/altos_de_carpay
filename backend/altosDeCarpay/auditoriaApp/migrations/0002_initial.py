import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auditoriaApp', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='logmodificacion',
            name='usuario',
            field=models.ForeignKey(blank=True, db_column='id_usuario', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='logs_modificacion', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddIndex(
            model_name='logmodificacion',
            index=models.Index(fields=['tabla_modificada', 'id_registro'], name='logs_modifi_tabla_m_53b6eb_idx'),
        ),
    ]
