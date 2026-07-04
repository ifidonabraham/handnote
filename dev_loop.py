import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WATCHED_EXTENSIONS = {".py", ".kv", ".json", ".txt"}
WATCHED_PATHS = [ROOT / "main.py", ROOT / "data"]


def iter_watched_files():
    for watched in WATCHED_PATHS:
        if watched.is_file():
            yield watched
            continue
        if watched.is_dir():
            yield from (path for path in watched.rglob("*") if path.is_file())


def snapshot():
    state = {}
    for path in iter_watched_files():
        if path.suffix.lower() not in WATCHED_EXTENSIONS:
            continue
        try:
            state[str(path)] = path.stat().st_mtime_ns
        except FileNotFoundError:
            continue
    return state


def launch_app():
    return subprocess.Popen([sys.executable, str(ROOT / "main.py")], cwd=str(ROOT))


def main():
    print("Starting HandNote dev loop. Edit files and save to restart the app.")
    print("Watching:")
    for item in WATCHED_PATHS:
        print(f"- {item}")

    process = launch_app()
    last_state = snapshot()

    try:
        while True:
            time.sleep(0.5)
            current_state = snapshot()
            if current_state == last_state:
                continue

            last_state = current_state
            print("Change detected. Restarting app...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            process = launch_app()
    except KeyboardInterrupt:
        print("Stopping dev loop...")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


if __name__ == "__main__":
    main()