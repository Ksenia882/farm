from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("core", "0003_copy_legacy")]
    operations = [migrations.DeleteModel(name="Record")]
