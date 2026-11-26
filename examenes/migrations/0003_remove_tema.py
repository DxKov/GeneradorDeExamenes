from django.db import migrations, models
import django.db.models.deletion


def migrar_preguntas_a_materia(apps, schema_editor):
    Pregunta = apps.get_model('examenes', 'Pregunta')
    Materia = apps.get_model('examenes', 'Materia')
    primera_materia = Materia.objects.first()

    for pregunta in Pregunta.objects.select_related('tema').all():
        if pregunta.tema_id and pregunta.tema:
            pregunta.materia_id = pregunta.tema.materia_id
        elif primera_materia:
            pregunta.materia_id = primera_materia.id
        pregunta.save(update_fields=['materia'])


class Migration(migrations.Migration):

    dependencies = [
        ('examenes', '0002_remove_pregunta_dificultad'),
    ]

    operations = [
        migrations.AddField(
            model_name='pregunta',
            name='materia',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='preguntas',
                to='examenes.materia',
            ),
        ),
        migrations.RunPython(migrar_preguntas_a_materia, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='pregunta',
            name='materia',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='preguntas',
                to='examenes.materia',
            ),
        ),
        migrations.RemoveField(
            model_name='pregunta',
            name='tema',
        ),
        migrations.DeleteModel(
            name='Tema',
        ),
    ]
