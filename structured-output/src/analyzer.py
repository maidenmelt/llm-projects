import json
from src.utils import get_logger, read_file, load_json, save_json, get_timestamp, cut_text
from src.client import send_message
from src.config import settings

logger = get_logger(__name__)


def get_prompt():
    prompt_path = settings.PROMPTS_DIR / settings.PROMPT_FILE
    logger.info(f"Загружаем промпт: {prompt_path}")
    return read_file(prompt_path)


def get_schema():
    schema_path = settings.SCHEMAS_DIR / settings.SCHEMA_FILE
    logger.info(f"Загружаем схему: {schema_path}")
    return load_json(schema_path)


def get_summary(text, retries=3):
    system_prompt = get_prompt()
    schema = get_schema()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Сделай дайджест:\n\n{text}"}
    ]

    for attempt in range(retries):
        try:
            logger.info(f"Запрос к модели, попытка {attempt+1}")
            result = send_message(messages, schema)
            if result and "summary" in result:
                return result["summary"]
        except Exception as e:
            logger.error(f"Ошибка: {e}")

    logger.error("Не удалось получить дайджест")
    return None


def analyze_one(post):
    post_id = post.get("id")
    text = post.get("text", "")
    post_type = post.get("type", "post")

    if len(text) < 20:
        logger.info(f"Пропускаем {post_id}: слишком короткий текст")
        return {
            "id": post_id,
            "summary": None,
            "status": "skipped",
            "type": post_type
        }

    logger.info(f"Анализируем {post_id}, {len(text)} символов")
    summary = get_summary(text)

    if summary:
        return {
            "id": post_id,
            "summary": summary,
            "status": "success",
            "type": post_type
        }
    else:
        return {
            "id": post_id,
            "summary": None,
            "status": "failed",
            "type": post_type
        }


def analyze_all(messages):
    logger.info(f"Всего сообщений: {len(messages)}")
    results = []

    for i, msg in enumerate(messages, 1):
        logger.info(f"--- {i}/{len(messages)} ---")
        result = analyze_one(msg)
        results.append(result)

        if i % 5 == 0:
            tmp_file = settings.RESULTS_DIR / f"tmp_{i}.json"
            save_json(results, tmp_file)

    return results