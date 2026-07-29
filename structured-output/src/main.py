from src.utils import get_logger, load_json, save_json, get_messages_from_data, get_timestamp, calc_stats
from src.config import settings
from src.analyzer import analyze_all

logger = get_logger(__name__)


def main():
    logger.info("Запускаем дайджест-анализатор")

    input_path = settings.DATA_DIR / settings.INPUT_FILE
    output_path = settings.RESULTS_DIR / settings.OUTPUT_FILE

    logger.info(f"Читаем данные: {input_path}")
    data = load_json(input_path)

    messages = get_messages_from_data(data)
    logger.info(f"Найдено сообщений: {len(messages)}")

    results = analyze_all(messages)

    final = {
        "exported_at": get_timestamp(),
        "total": len(messages),
        "input_file": settings.INPUT_FILE,
        "results": results
    }

    save_json(final, output_path)
    logger.info(f"Результаты сохранены: {output_path}")

    stats = calc_stats(results)
    logger.info(f"Успешно: {stats['success']}, Ошибок: {stats['failed']}")


if __name__ == "__main__":
    main()