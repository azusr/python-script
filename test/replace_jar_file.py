import zipfile
import os
import datetime
import shutil


def replace_file_in_jar(jar_path, new_file_path, target_full_path, output_jar=None, backup=True):
    """
    Replace a file inside a JAR with a new file, and update its modification time.
    Only the replaced file's timestamp will be updated.
    Optionally backup the original JAR before overwriting (with timestamped filename).
    Prints detailed logs in English.
    """
    if not output_jar:
        output_jar = jar_path + ".modified.jar"

    now = datetime.datetime.now().timetuple()[:6]  # current (Y,M,D,H,M,S)

    print(f"[INFO] Processing JAR: {jar_path}")
    print(f"[INFO] Target file in JAR: {target_full_path}")
    print(f"[INFO] Replacement file: {new_file_path}")
    print(f"[INFO] Temporary output JAR: {output_jar}")

    with zipfile.ZipFile(jar_path, 'r') as jar_in, \
            zipfile.ZipFile(output_jar, 'w', zipfile.ZIP_DEFLATED) as jar_out:

        replaced = False
        print("[INFO] Start extracting and rewriting entries...")
        for item in jar_in.infolist():
            if item.filename == target_full_path:
                print(f"[REPLACE] Replacing file: {item.filename}")
                info = zipfile.ZipInfo(filename=item.filename, date_time=now)
                with open(new_file_path, 'rb') as f:
                    jar_out.writestr(info, f.read())
                replaced = True
            else:
                print(f"[COPY] Keeping file: {item.filename}")
                data = jar_in.read(item.filename)
                jar_out.writestr(item, data)

        print("[INFO] Writing completed")

        if not replaced:
            raise FileNotFoundError(f"Target not found in JAR: {target_full_path}")

    # Backup original JAR with timestamp
    if backup:
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]  # 去掉最后3位微秒，保留毫秒
        dir_name, base_name = os.path.split(jar_path)
        name, ext = os.path.splitext(base_name)
        backup_name = f"{name}{timestamp}{ext}"
        backup_path = os.path.join(dir_name, backup_name)
        shutil.copy2(jar_path, backup_path)
        print(f"[BACKUP] Original JAR backed up at: {backup_path}")

    os.replace(output_jar, jar_path)
    print(f"[SUCCESS] Replaced {target_full_path} and updated its timestamp")
    print(f"[SUCCESS] Final JAR overwritten: {jar_path}")


# Usage example
if __name__ == "__main__":
    replace_file_in_jar(
        jar_path="utils.jar",
        new_file_path="Test.class",
        target_full_path="BOOT-INF/classes/com/demo/Test.class"  # full path required
    )
