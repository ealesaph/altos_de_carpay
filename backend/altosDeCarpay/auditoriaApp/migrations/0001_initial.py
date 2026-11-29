from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='LogModificacion',
            fields=[
                ('id_log', models.AutoField(primary_key=True, serialize=False)),
                ('fecha', models.DateTimeField(auto_now_add=True)),
                ('tabla_modificada', models.CharField(max_length=50)),
                ('id_registro', models.IntegerField()),
                ('valor_previo', models.TextField(blank=True, null=True)),
                ('valor_nuevo', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'logs_modificacion',
                'ordering': ['-fecha', '-id_log'],
            },
        ),
    ]
