import json
import datetime
import requests
import logging
from config import TELEGRAM_BOT_TOKEN, CHAT_ID

logging.basicConfig(
    filename='task_reminder.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

TASK_FILE = "tasks.json"

def load_tasks():
    try:
        with open(TASK_FILE, "r", encoding="utf-8") as f:
            tasks = json.load(f)
        return tasks
    except FileNotFoundError:
        logging.error(f"Arquivo {TASK_FILE} não encontrado.")
        return []
    except json.JSONDecodeError:
        logging.error(f"Erro ao decodificar {TASK_FILE}. Verifique o formato JSON.")
        return []

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        response = requests.post(url, data=payload, timeout=10)
        response.raise_for_status()
        logging.info(f"Mensagem enviada: {message}")
    except requests.RequestException as e:
        logging.error(f"Erro ao enviar mensagem: {e}")

def check_tasks():
    today = datetime.date.today()
    tasks = load_tasks()
    if not tasks:
        logging.info("Nenhuma tarefa encontrada.")
        return

    for task in tasks:
        try:
            exec_date = datetime.datetime.strptime(task["execution_date"], "%Y-%m-%d").date()
            reminder_days = task.get("reminder_days_before", 1)
            reminder_date = exec_date - datetime.timedelta(days=reminder_days)

            if today >= reminder_date and not task.get("notified", False):
                message = f"Lembrete: {task['title']} - {task['description']} (Data: {task['execution_date']})"
                send_telegram_message(message)
                task["notified"] = True
        except Exception as e:
            logging.error(f"Erro ao processar tarefa {task}: {e}")

    try:
        with open(TASK_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logging.error(f"Erro ao salvar tarefas: {e}")

if __name__ == "__main__":
    check_tasks()