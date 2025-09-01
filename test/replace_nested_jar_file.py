import io
import os
import shutil
import zipfile
from datetime import datetime
from zipfile import ZipInfo, ZIP_DEFLATED, ZIP_STORED

def replace_file_in_subjar(
        main_jar_path: str,
        sub_jar_path_in_main: str,
        target_file_path: str,
        new_file_path: str,
        output_jar_path: str = None
):
    """Replace files inside nested JARs within Spring Boot JAR"""
    if not os.path.exists(main_jar_path):
        raise FileNotFoundError(f"Main JAR not found: {main_jar_path}")

    if output_jar_path is None:
        output_jar_path = main_jar_path + ".modified.jar"

    # Extract and modify sub JAR
    with zipfile.ZipFile(main_jar_path, 'r') as main_jar:
        subjar_bytes = main_jar.read(sub_jar_path_in_main)

    subjar_in = io.BytesIO(subjar_bytes)
    subjar_out = io.BytesIO()

    with zipfile.ZipFile(subjar_in, 'r') as subjar_reader, \
            zipfile.ZipFile(subjar_out, 'w', ZIP_DEFLATED) as subjar_writer:

        replaced = False
        for item in subjar_reader.infolist():
            if item.filename == target_file_path:
                with open(new_file_path, 'rb') as f:
                    subjar_writer.writestr(item.filename, f.read())
                replaced = True
            else:
                subjar_writer.writestr(item, subjar_reader.read(item.filename))

        if not replaced:
            raise Exception(f"File not found: {target_file_path}")

    subjar_bytes_modified = subjar_out.getvalue()

    # Rebuild main JAR
    with zipfile.ZipFile(main_jar_path, 'r') as main_jar_reader, \
            zipfile.ZipFile(output_jar_path, 'w') as main_jar_writer:
        for item in main_jar_reader.infolist():
            if item.filename == sub_jar_path_in_main:
                info = ZipInfo(item.filename)
                info.date_time = item.date_time
                info.compress_type = ZIP_STORED
                info.file_size = len(subjar_bytes_modified)
                main_jar_writer.writestr(info, subjar_bytes_modified)
            else:
                main_jar_writer.writestr(item, main_jar_reader.read(item.filename))

    # Backup and replace
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{main_jar_path}.bak-{timestamp}"
    shutil.move(main_jar_path, backup_path)
    shutil.move(output_jar_path, main_jar_path)
    os.chmod(main_jar_path, 0o755)

    print(f"Replaced {target_file_path} in {sub_jar_path_in_main}")

# Usage
if __name__ == "__main__":
    replace_file_in_subjar(
        main_jar_path="app.jar",
        sub_jar_path_in_main="BOOT-INF/lib/utils.jar",
        target_file_path="config.xml",
        new_file_path="new_config.xml"
    )