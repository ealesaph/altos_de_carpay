import django.core.validators
import usuariosApp.models
import usuariosApp.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='Usuario',
            fields=[
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('id_usuario', models.AutoField(primary_key=True, serialize=False)),
                ('correo', models.EmailField(max_length=100, unique=True)),
                ('rut', models.CharField(max_length=12, unique=True, validators=[usuariosApp.validators.validar_rut])),
                ('nombre', models.CharField(max_length=50)),
                ('apellido_paterno', models.CharField(max_length=50)),
                ('apellido_materno', models.CharField(max_length=50)),
                ('telefono', models.CharField(blank=True, default='', max_length=20, validators=[django.core.validators.RegexValidator('^\\+?\\d{8,15}$', 'Ingrese un teléfono válido (ej.: +56912345678).')])),
                ('password', models.CharField(max_length=255, verbose_name='contraseña')),
                ('rol', models.CharField(choices=[('Cliente', 'Cliente'), ('Admin', 'Administrador')], default='Cliente', max_length=20)),
                ('estado', models.CharField(choices=[('Activo', 'Activo'), ('Inactivo', 'Inactivo')], default='Activo', max_length=20)),
                ('ultima_conexion', models.DateTimeField(blank=True, null=True)),
                ('consentimiento_datos', models.DateTimeField(blank=True, null=True)),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'db_table': 'usuario',
                'ordering': ['id_usuario'],
            },
            managers=[
                ('objects', usuariosApp.models.UsuarioManager()),
            ],
        ),
    ]
