import time
import os
import winreg

last_app_id = None

def get_steam_path():
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Valve\Steam"
        )
        steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
        return steam_path
    except Exception:
        return None

def read_last_lines(file_path, lines_count=200):
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            lines = file.readlines()
            return lines[-lines_count:]
    except Exception:
        return []

def get_game_name(steam_path, app_id):
    manifest_path = os.path.join(
        steam_path, "steamapps", f"appmanifest_{app_id}.acf"
    )

    if not os.path.exists(manifest_path):
        return "Неизвестная игра"

    try:
        with open(manifest_path, "r", encoding="utf-8", errors="ignore") as file:
            for line in file:
                if '"name"' in line:
                    return line.split('"')[3]
    except Exception:
        pass

    return "Неизвестная игра"

def parse_speed(line):
    if "rate:" in line:
        return str(round(float(line.split("rate:")[1].split("Mbps")[0].strip()), 1)) + " Мбит/сек"
    return "0 Мбит/сек"

def get_download_info(log_lines):
    global last_app_id

    speed = "0 Мбит/сек"
    status = "Пауза"
    app_id = None

    for line in reversed(log_lines):
        if "Downloading" in line:
            status = "Загрузка"
            break
        if "Suspended" in line:
            status = "Пауза"
            break

    for line in reversed(log_lines):
        if "AppID" in line:
            parts = line.split()
            for i in range(len(parts)):
                if parts[i] == "AppID":
                    app_id = parts[i + 1]
                    last_app_id = app_id
                    break
        if app_id:
            break

    if status == "Загрузка":
        for line in reversed(log_lines):
            if "Current download rate" in line:
                speed = parse_speed(line)
                break
    else:
        speed = "0 Мбит/сек"

    if app_id is None:
        app_id = last_app_id

    return app_id, speed, status

def main():
    steam_path = get_steam_path()

    if steam_path is None:
        print("Не удалось найти Steam")
        return

    log_path = os.path.join(steam_path, "logs", "content_log.txt")

    print("Отслеживание загрузки Steam...\n")

    for i in range(5):
        log_lines = read_last_lines(log_path)
        app_id, speed, status = get_download_info(log_lines)

        if app_id:
            game_name = get_game_name(steam_path, app_id)
        else:
            game_name = "Нет загрузки"

        print(f"Минута {i + 1}")
        print("Игра:", game_name)
        print("Статус:", status)
        print("Скорость:", speed)
        print("-" * 30)

        time.sleep(60)

if __name__ == "__main__":
    main()