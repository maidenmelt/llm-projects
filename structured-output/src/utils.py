import json
import logging
from pathlib import Path
from datetime import datetime
from src.config import settings


def get_logger(name, log_file=None):
    if log_file is None:
        log_file = name.replace("src.", "").replace(".", "_") + ".log"
    
    log_path = settings.LOGS_DIR / log_file
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    if logger.handlers:
        return logger
    
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


def read_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data, file_path):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def check_schema(data, schema):
    if not isinstance(data, dict):
        return False
    required = schema.get("required", [])
    for field in required:
        if field not in data:
            return False
    return True


def get_timestamp():
    return datetime.now().isoformat()


def cut_text(text, max_len=100):
    if len(text) <= max_len:
        return text
    return text[:max_len] + "..."


def get_messages_from_data(data):
    messages = []
    
    for post in data.get("posts", []):
        msg_id = post.get("id") or post.get("telegram_msg_id")
        text = post.get("text", "")
        
        if text and msg_id:
            messages.append({
                "id": f"post_{msg_id}",
                "text": text,
                "type": "post",
                "timestamp": post.get("message_date")
            })
        
        for comment in post.get("comments", []):
            comm_id = comment.get("id") or comment.get("telegram_msg_id")
            comm_text = comment.get("text", "")
            
            if comm_text and comm_id:
                messages.append({
                    "id": f"comment_{comm_id}",
                    "text": comm_text,
                    "type": "comment",
                    "timestamp": comment.get("message_date"),
                    "author": comment.get("author", "Anonymous")
                })
    
    return messages


def calc_stats(results):
    total = len(results)
    good = sum(1 for r in results if r.get("status") == "success")
    bad = total - good
    
    return {
        "total": total,
        "success": good,
        "failed": bad
    }