from django.db import migrations


def copy_records(apps, schema_editor):
    Record = apps.get_model("core", "Record")
    Farm = apps.get_model("core", "Farm")
    Asset = apps.get_model("core", "Asset")
    db = schema_editor.connection.alias
    for record in Record.objects.using(db).all().iterator():
        farm, _ = Farm.objects.using(db).get_or_create(owner_id=record.owner_id)
        Asset.objects.using(db).create(
            farm_id=farm.pk, category=record.section, name=record.name,
            location=record.location, quantity=record.quantity, unit=record.unit,
            date=record.date, notes=record.notes,
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0002_subsidy_farm_asset_financeentry_membership_sensor_and_more")]
    operations = [migrations.RunPython(copy_records, migrations.RunPython.noop)]
