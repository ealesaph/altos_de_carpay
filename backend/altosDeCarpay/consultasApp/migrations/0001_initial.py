from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Consulta',
            fields=[
                ('id_consulta', models.AutoField(primary_key=True, serialize=False)),
                ('asunto', models.CharField(max_length=150)),
                ('mensaje', models.TextField(max_length=2000)),
                ('fecha_envio', models.DateTimeField(auto_now_add=True)),
                ('respuesta', models.TextField(blank=True, default='', max_length=2000)),
                ('fecha_respuesta', models.DateTimeField(blank=True, null=True)),
                ('estado', models.CharField(choices=[('Pendiente', 'Pendiente'), ('Respondida', 'Respondida')], default='Pendiente', max_length=20)),
            ],
            options={
                'db_table': 'consulta',
                'ordering': ['-fecha_envio'],
            },
        ),
    ]
