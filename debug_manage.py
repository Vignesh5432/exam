import sys
import os
import traceback

log_file = "error_trace.txt"

def run():
    try:
        from django.core.management import execute_from_command_line
        execute_from_command_line(sys.argv)
    except Exception:
        with open(log_file, "w") as f:
            f.write(traceback.format_exc())
        raise

if __name__ == "__main__":
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
    run()
